# Order flow para WIN (B3) com dados do MetaTrader 5: o que existe, o que funciona, o que dá para implementar

Escopo: robô automático para WIN em MT5, corretora de varejo brasileira (ex.: Clear), dezembro de 2026. As notas separam três situações: (L) viável no MT5 ao vivo; (B) viável no backtest do MT5; (X) exige outra fonte de dados.

## 1. Quais dados o MT5 entrega para símbolos da B3 (ticks, flags, book, histórico, ID de corretora)?

### Takeaway
O MT5 entrega tick a tick de negócios (last, volume, time_msc) e, via CopyTicks, flags de lado agressor (TICK_FLAG_BUY/SELL). Na B3 essas flags funcionam na prática, mas não há garantia oficial e o comportamento depende da configuração do servidor da corretora. O book (DOM) só existe ao vivo: nem a corretora guarda histórico nem o Strategy Tester simula o book. A estrutura MqlTick não tem campo para corretora compradora/vendedora, então o ID do agente não está disponível no MT5.

### Cited Findings
**Campos de MqlTick e flags (documentação oficial)**
- Campos de MqlTick: `time`, `bid`, `ask`, `last` ("Price of the last deal"), `volume` ("Volume for the current Last price"), `time_msc` (milissegundos), `flags`, `volume_real` ("Volume for the current Last price with greater accuracy"). Não há campo para agente, corretora, ID do negócio ou tipo de negócio (direto, leilão etc.) — [MQL5 Docs: MqlTick](https://www.mql5.com/en/docs/constants/structures/mqltick)
- Flags: TICK_FLAG_BID, TICK_FLAG_ASK, TICK_FLAG_LAST ("tick has changed the last deal price"), TICK_FLAG_VOLUME, TICK_FLAG_BUY ("a tick is a result of a buy deal"), TICK_FLAG_SELL ("a tick is a result of a sell deal") — [MQL5 Docs: MqlTick](https://www.mql5.com/en/docs/constants/structures/mqltick)
- Valores numéricos relatados no fórum: TICK_FLAG_BUY = 32 e TICK_FLAG_SELL = 64. Ticks de agressão na B3 aparecem como 56 (LAST 8 + VOLUME 16 + BUY 32) e 88 (LAST + VOLUME + SELL 64) — [MQL5 forum 304098](https://www.mql5.com/en/forum/304098); [MQL5 forum 449638](https://mql5.com/en/forum/449638)

**CopyTicks / CopyTicksRange**
- COPY_TICKS_INFO devolve ticks com mudança de Bid/Ask. COPY_TICKS_TRADE devolve ticks com mudança de Last e volume. COPY_TICKS_ALL devolve todos, e os campos que não mudaram vêm preenchidos com o último valor conhecido. COPY_TICKS_ALL responde na hora; os outros modos gastam processamento extra sem ganho claro de velocidade — [MQL5 Docs: CopyTicks](https://www.mql5.com/en/docs/series/copyticks)
- A primeira chamada sincroniza a base de ticks em disco e baixa do servidor o que falta. Sem `from`/`count`, devolve no máximo 2000 ticks recentes. O cache guarda 4.096 ticks por símbolo, ou 65.536 quando há Market Depth aberto. EAs podem esperar até 45 s pela sincronização. Em indicadores a chamada retorna na hora com o que houver — [MQL5 Docs: CopyTicks](https://www.mql5.com/en/docs/series/copyticks)
- Bid e Ask iguais a zero, com as duas flags ligadas, indicam book vazio — [MQL5 Docs: CopyTicks](https://www.mql5.com/en/docs/series/copyticks)

**Confiabilidade do lado agressor na B3 (só evidência de fórum, nada oficial)**
- Flavio Jarabeck (2019, B3): "While CopyTicks() give me the TICK_FLAG_BUY / TICK_FLAG_SELL flags, SymbolInfoTick() does not." Ele encontrou depois um contorno, específico da B3, que identifica BUY/SELL no SymbolInfoTick pelos valores 56/88 — [MQL5 forum 304098](https://www.mql5.com/en/forum/304098)
- Na B3 aparecem ticks com flag ZERO que trazem preço e volume reais. Um usuário sugeriu "It may be the directs trade" (negócios diretos). Outro levantou a hipótese de negócios casados internamente pela corretora e depois informados à B3. Nenhuma das explicações foi confirmada — [MQL5 forum 304098](https://www.mql5.com/en/forum/304098)
- Ticks com BUY e SELL ao mesmo tempo (valor 96) também aparecem. Segundo o moderador Alain Verleyen, isso significa direção indefinida. Outro usuário recomenda checar esse caso primeiro e tratar como agressão única, somando o volume — [MQL5 forum 212349](https://www.mql5.com/en/forum/212349); [MQL5 forum 304098](https://www.mql5.com/en/forum/304098)
- Uma corretora brasileira (não identificada) mandava TICK_FLAG_VOLUME em ticks de bid/ask com o tamanho do book no campo volume, gerando os flags 50 e 84. Verleyen chamou esses dados de "obviously wrong" e atribuiu a uma configuração errada do servidor: o campo volume "is not intended to provide order book volume". A configuração do servidor não é documentada publicamente — [MQL5 forum 449638](https://mql5.com/en/forum/449638)
- Em outras corretoras e mercados há relatos de flags BUY/SELL sempre zeradas (por exemplo, FORTS/MOEX num thread antigo). Por isso o comportamento varia de servidor para servidor — [resumo de busca, threads MQL5 forum 396877](https://mql5.com/en/forum/396877/page37)

**Market Depth (book)**
- "Depth of Market is only broadcast online and is not available in the tester." "A broker does not have an archive of Depth of Market data on the server." A profundidade máxima vem da propriedade SYMBOL_TICKS_BOOKDEPTH — [MQL5 Book: Depth of Market](https://www.mql5.com/en/book/automation/marketbook)
- Para usar book no tester, o próprio livro do MQL5 sugere gravar o book ao vivo e ler os arquivos durante o teste — [MQL5 Book: Depth of Market](https://www.mql5.com/en/book/automation/marketbook)
- Artigo de 2024 sobre sistema baseado em book: "native testing is currently not supported" para BookEvent. O autor gera book sintético num símbolo customizado com CustomBookAdd. Um comentarista observa que SYMBOL_TICKS_BOOKDEPTH é a profundidade máxima, não o número de níveis ativos — [MQL5 Article 15748](https://www.mql5.com/en/articles/15748)

**Strategy Tester ("Every tick based on real ticks")**
- Usa "ticks from exchanges and liquidity providers" acumulados pela corretora. Se falta tick num minuto que tem barra, o tester gera ticks sintéticos (modo "Every tick") para aquele minuto. Ticks de minutos sem barra M1 são descartados. Com Market Depth exibido, as barras são construídas pelo Last — [MetaTrader 5 Help: Tick generation](https://www.metatrader5.com/en/terminal/help/algotrading/tick_generation)
- O relatório mostra a porcentagem de ticks reais (100% = todos reais). Quando há buracos, a simulação muda para ticks gerados — [resumo de busca, MQL5 articles/testing docs](https://mql5.com/en/docs/runtime/testing)
- A documentação do tester não diz explicitamente se TICK_FLAG_BUY/SELL são preservados nos ticks reais — [MetaTrader 5 Help: Tick generation](https://www.metatrader5.com/en/terminal/help/algotrading/tick_generation)
- Símbolos customizados: "The TICK_FLAG_BUY and TICK_FLAG_SELL flags are not added to the history of a custom symbol." O sistema recalcula as flags a partir dos campos preenchidos (bid/ask/last/volume). Um WIN contínuo montado como símbolo customizado (emendando vencimentos) perde o lado agressor — [MQL5 Book: custom symbol ticks](https://www.mql5.com/en/book/advanced/custom_symbols/custom_symbols_ticks)

**ID de corretora (compradora/vendedora)**
- MqlTick não tem campo de agente ou corretora ([MQL5 Docs](https://www.mql5.com/en/docs/constants/structures/mqltick)). Nenhuma fonte encontrada mostra o MT5 de varejo entregando esse dado da B3.
- O projeto DataFeed-ProfitDLL no GitHub usa a ProfitDLL da Nelogica para capturar tick a tick, analisar order flow e treinar modelos de ML para futuros da B3, inclusive WIN. É um exemplo de "outra fonte de dados" para quem precisa de mais que o MT5 — [GitHub: DataFeed-ProfitDLL](https://github.com/JordanielAlves/DataFeed-ProfitDLL)

### Inferences
- (L) Delta e CVD por agressor são viáveis ao vivo com CopyTicks/CopyTicksRange em COPY_TICKS_TRADE ou ALL, lendo os bits 32 e 64. Use CopyTicks, não SymbolInfoTick, ou aplique o contorno 56/88. Ticks com flag 0 (possíveis diretos) e com flag 96 (indefinidos) precisam de regra explícita: excluir ou classificar pelo tick rule ou pelo critério Last vs Bid/Ask.
- (B) O backtest com ticks reais deve carregar as flags se a corretora as gravou no histórico. Isso não está documentado e precisa ser testado empiricamente: rodar um EA no tester que conte ticks com flags 32/64 e comparar com o mesmo dia ao vivo. Em símbolo customizado as flags se perdem, então o backtest de delta tem que rodar contrato por contrato (WINZ26 etc.) no símbolo original da corretora.
- (X) Qualquer método que dependa do book (OBI, OFI de Cont, microprice, detecção de iceberg pelo book) não tem backtest nativo. Opções: gravar o book ao vivo por semanas ou meses (OnBookEvent → arquivo) e reproduzir; ou usar dados históricos de book de outra fonte (Profit/ProfitDLL, vendors de UMDF). O ID de corretora também exige outra fonte.
- Como o cache sobe para 65.536 ticks com Market Depth aberto, vale chamar MarketBookAdd mesmo em robôs que só usam ticks.

### Gaps
- Nenhuma documentação oficial (MetaQuotes, B3 ou Clear) confirma como o servidor MT5 das corretoras brasileiras mapeia o lado agressor do UMDF para TICK_FLAG_BUY/SELL, nem se negócios diretos, leilões e cross recebem flag 0.
- Não encontrei confirmação explícita de que o histórico de ticks reais usado pelo tester preserva as flags BUY/SELL para WIN. Precisa de teste empírico.
- Não encontrei o número típico de níveis (SYMBOL_TICKS_BOOKDEPTH) que a Clear e outras corretoras entregam para WIN no MT5, nem se o book é agregado por preço (MBP) ou por ordem.
- Não confirmei se o Profit da Nelogica ainda mostra corretora compradora/vendedora no times & trades em 2026. A busca não encontrou mudança de anonimização na B3.

## 2. Métodos de order flow e evidência de poder preditivo (e em que escala de tempo)

### Takeaway
A evidência acadêmica mais sólida está nas medidas baseadas no book. O OFI (Cont, Kukanov & Stoikov) explica a variação de preço contemporânea de forma linear, com inclinação inversamente proporcional à profundidade. O microprice (Stoikov 2018) prevê preço de curtíssimo prazo melhor que o mid. As duas medidas atuam em segundos e o efeito some rápido. O VPIN tem resultados contestados. Footprint, stacked imbalances, absorção e exaustão são ferramentas de prática de mercado sem validação acadêmica encontrada.

### Cited Findings
**OFI — Cont, Kukanov & Stoikov (2014), "The price impact of order book events"**
- Com dados NYSE TAQ de 50 ações americanas, "price changes are mainly driven by the order flow imbalance" (desequilíbrio entre oferta e demanda no melhor bid/ask). A relação é linear, "with a slope inversely proportional to the market depth". O resultado é robusto a sazonalidade e "stable across time scales". A relação preço–volume (raiz quadrada) é mais ruidosa que a relação com o OFI — [arXiv 1011.6402](https://arxiv.org/abs/1011.6402)
- A relação estudada é contemporânea (impacto em intervalos curtos), não uma previsão do retorno futuro — [arXiv 1011.6402](https://arxiv.org/abs/1011.6402)

**OFI multinível e previsão — Cont, Cucuringu & Zhang (Quantitative Finance 2023)**
- No impacto contemporâneo, depois de incluir o OFI de vários níveis, termos de cross-impact não acrescentam poder explicativo. Na previsão, OFIs defasados de outros ativos melhoram a previsão de retornos futuros, mas o efeito se concentra em horizontes curtos e "fades quickly" — [arXiv 2112.13213](https://arxiv.org/abs/2112.13213v4); [RePEc](https://econpapers.repec.org/RePEc:taf:quantf:v:23:y:2023:i:10:p:1373-1393)
- Na versão 1 do paper, os modelos de previsão fora da amostra tinham R² negativo. O modelo com cross-impact melhorava o R², mas continuava negativo. Ou seja, o poder preditivo do OFI para retornos futuros é fraco — [arXiv 2112.13213v1](https://arxiv.org/abs/2112.13213v1)
- Um estudo com E-mini S&P 500 agrega eventos do book em intervalos de 1 segundo para medir OFI. É um modelo metodológico útil para WIN — [arXiv 2508.06788](https://arxiv.org/pdf/2508.06788)
- O OFI só do topo do book pode não enxergar ordens grandes em níveis mais profundos, o que motiva o OFI multinível (MLOFI) — [arXiv 2012.12555](https://arxiv.org/pdf/2012.12555)

**Microprice — Stoikov (2018), Quantitative Finance 18(12):1959–1966**
- "The micro-price estimated using high-frequency data is empirically a better predictor of short-term prices than the mid-price or the weighted mid-price." É o mid ajustado pela expectativa de movimentos futuros do mid, condicionada ao spread e ao desequilíbrio do book, e calculada recursivamente a partir de dados de topo do book — [RePEc/IDEAS](https://ideas.repec.org/a/taf/quantf/v18y2018i12p1959-1966.html); [Slides Stoikov, Gatheral60](https://www.ma.imperial.ac.uk/~ajacquie/Gatheral60/Slides/Gatheral60%20-%20Stoikov.pdf)

**VPIN — Easley, López de Prado & O'Hara vs Andersen & Bondarenko**
- O VPIN é atualizado em tempo de volume e não exige estimar parâmetros não observáveis. Os autores propõem o indicador como medida de toxicidade do fluxo, em trabalho centrado no E-mini S&P 500 — [SSRN 1695596](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1695596); [RFS](https://academic.oup.com/rfs/article-abstract/25/5/1457/1569929)
- Andersen & Bondarenko (J. Financial Markets 2014) acham o VPIN um "poor predictor of short run volatility". Ele atingiu o máximo histórico depois do flash crash, não antes, e o conteúdo preditivo vem principalmente de uma relação mecânica com a intensidade de negociação. O mesmo limiar foi cruzado em pelo menos duas outras ocasiões sem turbulência. As propriedades do VPIN dependem muito da classificação de trades (bulk volume vs tick) — [Kellogg](https://www.kellogg.northwestern.edu/academics-research/research/detail/2014/vpin-and-the-flash-crash/); [RePEc finmar v17](https://ideas.repec.org/a/eee/finmar/v17y2014icp1-46.html); [CREATES rp13-43](https://repec.econ.au.dk/repec/creates/rp/13/rp13_43.pdf)
- Contraponto: Kang et al. (JFM 2019), com futuros do KOSPI 200, concluem que o VPIN com classificação bulk volume "strongly predicts future short-term price volatility" — [Strathprints](https://strathprints.strath.ac.uk/69344/1/Kang_etal_JFM_2019_Flow_toxicity_of_high_frequency_trading_and_its_impact_on_price_volatility.pdf)
- Ponto comum aos dois lados: o VPIN prevê, no máximo, volatilidade ou toxicidade. Não prevê direção.

**Delta / CVD / footprint em MQL5 (prática)**
- Artigo do MQL5 de junho de 2026 ("Market Microstructure in MQL5 Part 6: Order Flow", Max Brown, dados de NQ): "At tick level, the aggressor side of each trade is directly observable." Sem ticks, o artigo usa uma aproximação por OHLC (posição do fechamento no range × volume). O próprio autor avisa: "VPIN_OHLC() is not the Easley-López de Prado-O'Hara VPIN", trate "as a directional indicator only", e barras de volume ou dólar são o caminho teoricamente correto — [MQL5 Article 22939](https://www.mql5.com/en/articles/22939)
- O artigo 15748 (book em MQL5) recomenda não basear um sistema só no book e usá-lo para identificar zonas de liquidez junto com outras ferramentas — [MQL5 Article 15748](https://www.mql5.com/en/articles/15748)
- Heurística de fallback do fórum para feeds sem lado agressor: `Last == Ask ? BUY : SELL` — [resumo de busca, MQL5 forum 293921](https://mql5.com/en/forum/293921/9815393)

### Inferences
- Escala de tempo: a evidência de OFI e microprice vale para segundos até poucos minutos e decai rápido. Com a latência de um feed MT5 de varejo (servidor da corretora → terminal → envio de ordem), sobra pouca margem para explorar o OFI como sinal direcional puro contra HFTs co-localizados. O uso mais realista é como filtro ou confirmação de entradas baseadas em outra lógica, ou para escolher entre ordem passiva e agressiva.
- Delta e CVD (L e possivelmente B) são as únicas medidas de order flow que talvez tenham backtest nativo no MT5, já que dependem só dos ticks de negócio com flags. Footprint/cluster (volume por preço × lado), stacked imbalances (desequilíbrio diagonal bid×ask por nível de preço), absorção (agressão grande sem avanço de preço) e exaustão (queda do delta no extremo) podem ser calculados a partir desses mesmos ticks. Faltam evidências acadêmicas, então cada regra precisa ser validada fora da amostra pelo próprio usuário.
- OBI, OFI e microprice são viáveis ao vivo (L: MarketBookAdd + OnBookEvent + MarketBookGet). Para backtest (X), é preciso gravar o book. A detecção de iceberg pode ser aproximada ao vivo cruzando ticks de negócio com o book: volume executado num preço maior que o volume visível naquele nível, com o nível se recompondo. Sem book histórico, não há como validar no tester.
- Sobre a mudança 'sem ID de corretora': métodos tipo "acompanhar o player X" (populares no Profit) não podem ser implementados no MT5.

### Gaps
- Não encontrei estudo acadêmico revisado por pares que valide footprint, stacked imbalances, absorção ou exaustão como sinais preditivos.
- Não encontrei evidência acadêmica específica sobre detecção de icebergs ou agrupamento de tamanhos de trade (trade-size clustering) em futuros de índice. Isso ficou fora das buscas.
- Não extraí os R² numéricos nem a janela exata (ex.: 10 s) do paper de Cont–Kukanov–Stoikov: o abstract não traz esses números.

## 3. Estudos específicos sobre B3, Ibovespa futuro e WIN

### Takeaway
A literatura de microestrutura e order flow para WIN/IND é escassa. Os trabalhos brasileiros encontrados tratam de DI e dólar (toxicidade/VPIN, fluxo de ordens no câmbio) ou de desempenho de day traders. O estudo mais relevante para WIN mostra que a esmagadora maioria dos day traders pessoa física perde dinheiro.

### Cited Findings
- Chague, De-Losso & Giovannetti, "Day Trading for a Living?": todas as 19.646 pessoas que fizeram day trade de mini-Ibovespa pela primeira vez entre 2013 e 2015 (dados da CVM). Só 1,1% ganhou mais que o salário mínimo e 0,5% mais que o salário inicial de um caixa de banco. Não há evidência de aprendizado — [IDEAS/RePEc](https://ideas.repec.org/p/fgv/eesptd/525.html); [Quantpedia summary](https://quantpedia.com/retail-day-trading-is-an-uphill-battle/)
- Follow-up de Chague & Giovannetti sobre day trade na pandemia, publicado na Revista Brasileira de Finanças em 2025 — [RBFin](https://periodicos.fgv.br/rbfin/article/download/94291/87989/218914); [FGV EESP](https://portal.fgv.br/sites/default/files/uploads/eesp-pesquisa-day-trade-e-pandemia.pdf)
- Ribeiro, Correia & Paiva (2022), conforme resultado de busca: usam dados intradiários de DI e dólar comercial na B3 (set/2018 a ago/2019) e regressão linear múltipla para medir o efeito da toxicidade (VPIN) sobre a liquidez. Não cobre Ibovespa/WIN — [resultado de busca; possíveis hosts: revistas.face.ufmg.br](https://revistas.face.ufmg.br/index.php/contabilidadevistaerevista/article/view/7540/3878) (URL não verificada diretamente)
- Estudos da PUC-Rio e da FGV sobre fluxo de ordens no dólar futuro definem o agressor como o agente que fecha negócio contra a ordem de outro. Relatam que o fluxo de ordens no mercado futuro tem "elevado poder explicativo" sobre a variação do dólar à vista — [PUC-Rio Maxwell](https://www.maxwell.vrac.puc-rio.br/11912/11912_6.PDF); [FGV RBE](https://periodicos.fgv.br/rbe/article/download/1907/2397/8131) (resumidos pela ferramenta de busca, não lidos na íntegra)
- Mudanças estruturais recentes na B3: Midpoint Order Book e Book of Block Trade (BBT) para grandes lotes, cujas ofertas não interagem com o livro central nem aparecem no Market Data (FAQ atualizada em 02/04/2026). Há também a consulta da CVM sobre internalização de ordens e a proposta de RLP — [B3 notícia](https://www.b3.com.br/pt_br/noticias/solucoes-da-b3-para-negociacao-de-grandes-lotes-de-ativos-entram-em-operacao.htm); [B3 FAQ Grandes Lotes v2](https://www.b3.com.br/data/files/0C/B7/4A/15/CA27D910973186D9AC094EA8/FAQ%20-%20Negociacao%20Grandes%20Lotes%20_PT_%20-%20V2.pdf); [Bora Investir/B3 sobre internalização](https://borainvestir.b3.com.br/noticias/b3-nao-se-opoe-a-internalizacao-de-ordens-defende-limites-e-alerta-para-riscos-em-relacao-a-precos-liquidez-e-transparencia/)

### Inferences
- Não há base acadêmica brasileira que confirme o poder preditivo de delta, OFI ou footprint no WIN. A validação terá que ser feita com dados próprios.
- Fluxo que não passa pelo livro central (block trades, midpoint, internalização/RLP se aprovada) pode reduzir a representatividade do tape e do book visíveis. Isso é mais relevante para ações que para WIN, mas vale monitorar.

### Gaps
- Não encontrei dissertações da USP, FGV ou Insper sobre OFI, delta ou HFT especificamente no WIN/IND. As buscas em português e inglês ("fluxo de ordens mini índice", "VPIN Ibovespa") não retornaram nada específico.
- Não achei números públicos sobre a participação de HFT ou algoritmos no WIN.

## 4. Implementações MQL5 existentes e armadilhas práticas (volume, diretos, leilão, rolagem, latência)

### Takeaway
Existem artigos e threads no MQL5 com receitas para delta por flags e book em MQL5, mas quase nada validado para WIN. As armadilhas principais: usar tick volume em vez de volume real; ticks com flag 0 ou 96; flags dependentes da corretora; ausência de book histórico; perda de flags em símbolos customizados (rolagem); e latência do varejo.

### Cited Findings
- Artigos de referência no mql5.com: Order Flow por aproximação OHLC (Part 6, 2026) ([22939](https://www.mql5.com/en/articles/22939)); indicador de book + gerador de book sintético via CustomBookAdd ([15748](https://www.mql5.com/en/articles/15748)); thread de Flavio Jarabeck, da B3, sobre flags BUY/SELL ([304098](https://www.mql5.com/en/forum/304098)); publicações de Heraldo Almeida sobre ticks e B3, aparecidas na busca ([perfil](https://www.mql5.com/en/users/heraldoalmeida/publications)).
- O artigo 22939 lê volume com `CopyTickVolume` (tick volume) na versão OHLC. Para WIN, o correto é usar volume real (`volume`/`volume_real` dos ticks, ou `CopyRealVolume` nas barras) — [MQL5 Article 22939](https://www.mql5.com/en/articles/22939); [MQL5 Docs MqlTick](https://www.mql5.com/en/docs/constants/structures/mqltick)
- Negócios diretos: hipótese, não confirmada, de que aparecem como ticks com flag 0 que trazem preço e volume — [MQL5 forum 304098](https://www.mql5.com/en/forum/304098)
- Flag de volume em ticks de bid/ask em algumas corretoras brasileiras, misturando volume de book no campo volume: tratar como erro de servidor e filtrar (exigir TICK_FLAG_LAST) — [MQL5 forum 449638](https://mql5.com/en/forum/449638)
- Rolagem e símbolos customizados: emendar contratos num símbolo customizado apaga TICK_FLAG_BUY/SELL — [MQL5 Book custom symbol ticks](https://www.mql5.com/en/book/advanced/custom_symbols/custom_symbols_ticks)
- O tester não deixa testar o dia corrente; símbolos customizados contornam isso — [MQL5 Book custom symbol ticks](https://www.mql5.com/en/book/advanced/custom_symbols/custom_symbols_ticks)
- Buracos de ticks reais são preenchidos com ticks sintéticos (sem flags reais). Conferir a porcentagem de ticks reais no relatório — [MetaTrader 5 Help: Tick generation](https://www.metatrader5.com/en/terminal/help/algotrading/tick_generation)

### Inferences
- Filtros recomendados para delta/CVD no WIN: (1) considerar só ticks com TICK_FLAG_LAST; (2) BUY e SELL exclusivos → somar volume com sinal; (3) flag 96 → indefinido, excluir ou classificar por Last vs Bid/Ask do tick anterior; (4) flag 0 com volume → provável direto, excluir do delta e contar à parte; (5) excluir o período de leilão de abertura e leilões intradiários. O tick único da abertura concentra o volume do leilão, que não tem agressor de verdade. Os horários dependem da grade da B3 e do horário de verão, que não verifiquei.
- Rolagem: rodar backtests em cada vencimento (WIN$ ou WINxx), usar o contrato de maior liquidez e não comparar CVD entre contratos. Zerar o CVD por sessão.
- Latência: o sinal de OFI e microprice decai em segundos ([Cont et al. 2023](https://arxiv.org/abs/2112.13213v4)), e o caminho do varejo passa pelo servidor MT5 da corretora. Na prática, o order flow serve melhor como contexto em escala de minutos (delta acumulado por barra, divergência de CVD, absorção em níveis) do que como gatilho de latência.
- Volume: tick volume (número de ticks) não é volume real. Em WIN use sempre volume real de contratos, já que a bolsa informa.

### Gaps
- Não encontrei produtos no CodeBase/Market do MQL5 validados especificamente para footprint de WIN, nem estatísticas de desempenho deles.
- Não verifiquei os horários atuais de leilão e call de abertura do WIN na B3 (dez/2026), nem como os ticks de leilão chegam no MT5 (flags).
- Não encontrei medições publicadas de latência do feed MT5 da Clear ou de outras corretoras brasileiras.
