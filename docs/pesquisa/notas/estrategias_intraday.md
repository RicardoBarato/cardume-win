# Estratégias intraday em futuros de índice (ES/NQ, DAX, WIN/IND): evidência empírica para um robô WINFUT no MT5

Escopo: famílias de estratégia intraday ordenadas pela força da evidência (acadêmica + replicações práticas robustas), com parâmetros, holding, desempenho após custos, decaimento e modos de falha. Data de referência: dez/2026. Notas por questão-chave; a última seção traz o ranking consolidado.

---

## Q1. Market intraday momentum (1ª meia hora/resto do dia -> última meia hora): Gao et al. (2018), Baltussen et al. (2021), replicações e Brasil

### Takeaway
É o efeito intraday com evidência acadêmica mais forte e mais replicada: aparece em mais de 60 futuros, 1974–2020, inclusive ES, NQ e DAX, e tem mecanismo econômico plausível (hedge de gamma de market makers de opções e ETFs alavancados). Mas o R² é pequeno (cerca de 2–3%), o retorno por trade é de poucos bps, e os próprios autores não descontam custos. Não achei nenhum estudo que teste o efeito no Ibovespa/WIN: para o Brasil ele é hipótese, não fato.

### Cited Findings
- **Gao, Han, Li & Zhou (2018, JFE 129(2))**: em dados intraday de 1999–2012 (versão citada pelo resumo), o retorno da 1ª meia hora prevê o da última meia hora. A previsibilidade é mais forte em dias de alta volatilidade, alto volume, recessões e dias de anúncio macro. Os autores atribuem o efeito a day traders e investidores informados que negociam na abertura e no fechamento. — [Alpha Architect (resumo)](https://alphaarchitect.com/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/); [PDF do paper (cópia mql5)](https://c.mql5.com/forextsd/forum/173/intraday_momentum_-_the_first_half-hour_return_predicts_the_last_half-hour_return.pdf) (PDF não relido nesta sessão)
- **Baltussen, Da, Lammers & Martens (2021), "Hedging demand and market intraday momentum", JFE 142(1):377–403.** Amostra de mais de 60 futuros (ações, bonds, commodities, moedas), dez/1974 a mai/2020. O retorno da última meia hora (LH) é previsto positivamente pelo retorno do resto do dia (r_ROD) e reverte nos dias seguintes. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0304405X21001598); [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:142:y:2021:i:1:p:377-403); [PDF (Da/Notre Dame)](https://academicweb.nd.edu/~zda/intramom.pdf)
- **Universo de índices em Baltussen et al. (Tabela A1, lido no PDF):** YM, ES (desde 1982), NQ, Russell, MidCap, AEX, **DAX (1997–2020)**, SMI, Euro Stoxx 50, CAC, IBEX, FTSE MIB, FTSE 100, Nikkei, TOPIX, SPI 200 e S&P Canada 60. **Não há Ibovespa nem outro emergente.** — [PDF](https://academicweb.nd.edu/~zda/intramom.pdf)
- **Magnitudes para equity futures (Tabela 4, pooled, coeficientes ×100):** β(1ª meia hora) = 4,76 (t = 6,66), R² = 1,94%, mas o **R² fora da amostra fica em −1,40%** só com a 1ª meia hora. β(r_ROD) = 4,14 (t = 7,50), R² = 2,91%, R² OOS = 2,77%. β(penúltima meia hora) = 8,83 (t = 4,95). A última meia hora do dia anterior tem β negativo (−6,68), ou seja, reverte. — [PDF](https://academicweb.nd.edu/~zda/intramom.pdf)
- **Implicação de desenho:** o sinal "resto do dia até 30 min antes do fechamento" (r_ROD) domina o sinal "só a 1ª meia hora". — [PDF](https://academicweb.nd.edu/~zda/intramom.pdf)
- **Estratégia de timing em equity futures (Tabela 6, carteira 1/N, sem custos), comparação de sinais:**

  | Sinal | Retorno a.a. | Vol | Sharpe | Acerto |
  |---|---|---|---|---|
  | 1ª meia hora | 4,21% | 3,95% | 1,07 | 55% |
  | 1ª meia hora e r_ROD concordando (não opera se divergem) | 5,47% | 3,42% | 1,60 | 61% |
  | r_ROD | 6,86% | 3,96% | 1,73 | 55% |
  | Benchmark "Always Long" na última meia hora | — | — | 0,11 | — |

  — [PDF](https://academicweb.nd.edu/~zda/intramom.pdf)
- **Subamostras:** o efeito aparece em 1974–1999 (β da 1ª meia hora = 3,73, t = 2,74) e em 2000–2020 (β = 4,97, t = 6,06). Não houve decaimento até 2020; em fev–mai/2020 a performance foi forte. — [PDF](https://academicweb.nd.edu/~zda/intramom.pdf)
- **Custos, segundo os autores:** "we do not consider transaction costs". O rebalanceamento diário pode tornar a estratégia inexplorável para muitos investidores. Mesmo assim, no ES o Sharpe líquido continua positivo com custo de 1 tick. — [PDF](https://academicweb.nd.edu/~zda/intramom.pdf)
- **Mecanismo:** o momentum intraday é muito mais forte em dias de gamma líquida negativa dos market makers; em dias de gamma positiva não é significativo. — [Alpha Architect](https://alphaarchitect.com/hot-topic-does-gamma-hedging-actually-affect-stock-prices/); [Tinbergen](https://tinbergen.nl/publication/168044/hedging-demand-and-market-intraday-momentum)
- **Atualização para 2008–out/2024 em futuros:** os padrões persistem. A maior parte da previsibilidade da última meia hora vem dos **últimos 10 minutos**, e a maioria das estratégias de momentum ou reversão intraday pode não ser viável após custos, sobretudo em bonds e moedas. — [Aalto (tese, via resumo de busca; página bloqueada para fetch)](https://aaltodoc.aalto.fi/items/1011f043-edd1-4cb2-9694-b1216d77561f)
- **Evidência internacional:** em 16 índices de mercados desenvolvidos (sem Brasil, pelo que indica o resumo), a relação entre 1ª e última meia hora é positiva e significativa em pool. — [Li, Sakkas & Urquhart, "Intraday Time Series Momentum: International Evidence"](https://centaur.reading.ac.uk/95566/1/Accepted-Version.pdf); [versão FoFI 2020](http://wp.lancs.ac.uk/fofi2020/files/2020/04/FoFI-2020-092-Zeming-Li.pdf)
- **Outro emergente/Ásia:** um estudo sobre o KOSPI relata resultados de market intraday momentum robustos a custos (spread cotado ou efetivo). — [resultado de busca: Semantic Scholar PDF "Market Intraday Momentum with New Measures..."](https://pdfs.semanticscholar.org/f318/9fbb43163889c153dd0735c3140d8a5ac940.pdf) (não lido na íntegra)
- **Backtest prático em emergente (NIFTY, Índia):** ficou um pouco de edge a 2 pontos de custo por round trip e nada a custos normais de futuros; os anos foram mistos (perdas nos 2 anos anteriores, ganhos nos 18 meses seguintes). Não é revisado por pares. — [The Algo Bench](https://thealgobench.com/strategies/nifty-intraday-momentum/)

### Inferences
- **Para o WIN:** a forma mais defensável é a de Baltussen: sinal = retorno de (fechamento anterior ou abertura) até cerca de 30 min antes do fim do pregão à vista; operar a direção na última meia hora; saída no fechamento; opcionalmente exigir concordância com a 1ª meia hora, o que melhora o Sharpe e reduz trades.
  - Implementável só com OHLC em MQL5; não precisa de order flow.
  - O "fechamento" relevante no Brasil é o do Ibovespa à vista (call de fechamento da B3), não o fim do WIN, que negocia alguns minutos a mais. Isso precisa ser verificado na grade horária vigente.
- **Mecanismo no Brasil:** o mecanismo de gamma depende de um mercado grande de opções de índice e ETFs alavancados, que é pequeno no Brasil (opções de IBOV/BOVA11 têm liquidez muito menor que as de SPX). O canal de rebalanceamento tardio e de informação pode existir, mas a magnitude deve ser menor. É **hipótese a testar**, não premissa.
- **Spillover dos EUA:** como o pregão brasileiro se sobrepõe ao de NY, a última meia hora do Ibovespa pode herdar parte do momentum do S&P (lead-lag; ver Q5). Testar o sinal r_ROD do próprio WIN e o do ES como variáveis separadas.
- **Ordem de grandeza (inferência a partir do Sharpe ~1–1,7 bruto com vol de ~4% a.a.):** o retorno médio por trade fica na casa de poucos bps. No WIN, com tick de 5 pontos (~0,003–0,004% do índice), 1–2 ticks de custo total podem consumir parte relevante do edge.

### Gaps
- Nenhum estudo acadêmico encontrado de market intraday momentum no Ibovespa futuro/WIN/IND.
- Não verifiquei os números exatos de Gao et al. (R², Sharpe do timing). O PDF não foi relido nesta sessão.
- A tese da Aalto (2008–2024) foi bloqueada por bot-protection; os números vêm só do snippet da busca.

---

## Q2. Opening Range Breakout (Crabel; Zarattini & Aziz 2023) e "Beat the Market" (Zarattini, Aziz & Barbon 2024/25)

### Takeaway
O ORB de 5 minutos tem edge direcional pequeno e real **bruto** (~0,1R por trade contra direção aleatória em NQ, DAX e FTSE). O ganho divulgado (33% a.a. em QQQ) depende de custo zero, alavancagem de 4x e da amostra 2016–2023. Replicações independentes com custos dão **líquido ≈ zero**, e um teste pré-registrado em NQ **falhou fora da amostra** (2015–2019). O "noise area + VWAP" da Concretum em SPY tem números melhores (Sharpe 1,33 líquido, 2007–2024), mas não encontrei replicação independente em futuros com custos.

### Cited Findings
- **Zarattini & Aziz (2023), "Can Day Trading Really Be Profitable?" (SSRN 4416622):**
  - Regra: direção do 1º candle de 5 min de QQQ; entrada na abertura do 2º candle; stop no extremo oposto do 1º candle; alvo de 10R ou saída no fechamento; risco de 1% por trade; alavancagem máxima de 4x.
  - Resultado: 2016–fev/2023, 1.795 trades, CAGR de 33,2% contra 14,9% do buy & hold, **assumindo slippage zero**. — [SSRN](https://papers.ssrn.com/abstract=4416622); [CXO Advisory](https://www.cxoadvisory.com/technical-trading/day-trading-with-an-opening-range-breakout-strategy); [Concretum](https://concretumgroup.com/can-day-trading-really-be-profitable/)
- **Replicação em 5 CFDs de índice (NQ, SPX, Dow, DAX, FTSE), jan/2015–jun/2026, regra idêntica e sem otimização:**
  - Bruto: NQ +0,131R (t = 2,9, acerto de 23%); SPX +0,119R (t = 2,4); DAX +0,116R (t = 2,4); Dow +0,048R e FTSE +0,050R (n.s.).
  - Líquido (spread e slippage de NQ 2,5 pts, SPX 0,8, Dow 4, DAX 2,5, FTSE 1,5, cerca de 6–12% do risco por trade): NQ +0,002R (t = 0,0), SPX −0,081R, Dow −0,081R, DAX −0,038R, FTSE −0,079R. Nenhum mercado é distinguível de zero e quatro de cinco ficam negativos.
  - Contra direção aleatória (líquido), o edge persiste: NQ +0,124R (t = 2,1), DAX +0,128R (t = 2,5), FTSE +0,106R (t = 2,0). Ou seja, **o sinal existe, mas é do tamanho do spread**.
  - Por época: 2015–2017 foi negativa em todos os mercados (significativamente em NQ e SPX). No OOS 2021–2026, o NQ chega a +0,06R no máximo.
  - Limite: só CFDs; não testou futuros com custo só de corretagem.

  — [MQL5 blog, "The opening-range breakout paper, replicated on five indices: gross reproduced, net zero"](https://www.mql5.com/en/blogs/post/776235)
- **Teste pré-registrado em NQ/MNQ com ordens reais no QuantConnect:**
  - Regra: direção do 1º candle de 5 min de QQQ; filtro de volume (9:31–9:34 ≥ média de 14 sessões); ordem stop no extremo do range válida até 11:30; saída às 15:55.
  - Desenvolvimento (2020–2026): 51 variantes, deflated Sharpe de 0,83 contra hurdle registrado de 0,95; anualizado de 16,8%, Sharpe 0,63.
  - **OOS 2015–2019:** −4,0% a.a., Sharpe −0,33, MDD −31,7%, −0,005R/trade, pior que 70% das rodadas aleatórias.
  - Concentração e execução: os 10 melhores trades geraram 66% do lucro e o trade mediano é −1R. O slippage foi de 0,16R/trade com dados de 1 min contra 0,04R com dados de 1 s (viés de fill no fechamento do minuto de gatilho).
  - Usar direção e volume do próprio futuro em vez de QQQ perdeu dinheiro (Sharpe −0,31).
  - O volume do 1º minuto do vendor mudou 4x e depois 0,1x entre 2025 e 2026 (inclusão inconsistente do leilão), o que contamina filtros de volume.

  — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/21814/opening-range-breakout-on-nasdaq-100-futures-pre-registered-replicated-with-real-orders-failed-out-of-sample/)
- **Estudo de falsificação acadêmico (arXiv 2605.04004, Mesfin, v3 set/2026):** 14 famílias de sinais de momentum intraday baseados em OHLCV em MNQ, 947 dias de barras de 5 min (2021–2025), walk-forward expansivo, piso de fricção de 2,0 pts e 5 critérios (t líquido OOS ≥ 2, ≥ 30 trades por fold, líquido positivo, direção estável em 2023/24/25, permutação p < 0,001).
  - **Nenhuma família passa.** Onze têm bruto de só 0,07–1,50 pt, abaixo do custo.
  - O ORB long tem t = 0,88 e é instável entre anos; o gap continuation short tem bruto de +16,5 pts, mas t = 1,46 e falha em estabilidade.
  - Dois controles positivos mostram que o método detecta edge real ("RTH Confluence", t = 3,11; "London Session B", t = 4,30).

  — [arXiv abs](https://arxiv.org/abs/2605.04004)
- **Zarattini, Aziz & Barbon, "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)" (SFI RP 24-97; versão de 03/02/2025):**
  - Desempenho: 2007–início de 2024, **1.985% total líquido de custos, 19,6% a.a., Sharpe 1,33**; MDD de cerca de −25% segundo resumo de terceiros.
  - "Noise Area": bandas = abertura × (1 ± média, nos últimos 14 dias, do movimento absoluto desde a abertura até aquele minuto), com ajuste da banda pelo gap overnight.
  - Entrada long quando o preço rompe max(banda superior, VWAP); short quando rompe min(banda inferior, VWAP).
  - O VWAP e a banda funcionam como trailing stop; checagem em intervalos (ex.: a cada 30 min); zerado no fechamento; dimensionamento por volatilidade.
  - Os autores avaliam comissões e slippage. — [SFI](https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy); [IDEAS/RePEc](https://ideas.repec.org/p/chf/rpseri/rp2497.html); [PDF (Univ. St. Gallen)](https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content); [CXO Advisory](https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/)
- **Prêmio:** a estratégia de momentum intraday da equipe de Barbon ficou em 4º lugar nos Quantpedia Awards 2025. — [FSI/Univ. St. Gallen](https://fsi.unisg.ch/de/newsdetail/news/quantpedia-awards-2025-fsis-barbon-and-team-secure-4th-place-with-intraday-momentum-strategy/)
- **Sem paper de futuros da Concretum:** não encontrei paper da Concretum aplicando a "noise area" em ES/NQ/DAX com resultados publicados. A newsletter cita Baltussen et al. como base teórica. — [Concretum Pills 7](https://concretumgroup.substack.com/p/concretum-pills-7)
- **Prática no WIN:** blogs brasileiros descrevem "rompimento da abertura" (máxima/mínima dos primeiros minutos) com filtro de horário como setup comum no WIN, sem estatística. — [TraderBot blog](https://blog.traderbot.com.br/setup-para-mini-indice-o-que-muda-no-win/)

### Inferences
- **ORB "puro" de 5 min:** o edge bruto (~0,1R) é da ordem do custo. No WIN, com stop curto (ex.: 1º candle de 5 min de 150–300 pts) e custo total de 1–2 ticks (5–10 pts) mais slippage em stop, o custo seria cerca de 3–7% do R; a viabilidade depende do custo real e da qualidade do fill da ordem stop.
  - Exige backtest com ticks reais ("Every tick based on real ticks" no MT5) e não com OHLC de 1 min, por causa do viés de fill documentado (0,16R contra 0,04R).
- **Noise area + VWAP:** é a variante com melhor relação evidência/custo, porque opera menos vezes, segura trend days e usa o VWAP como trailing.
  - É implementável em MQL5 com OHLC e volume. No WIN, o volume real (contratos) existe, então o VWAP do dia pode ser calculado de forma exata.
  - Mesmo assim, o resultado é in-sample dos próprios autores em um único ativo; tratar como hipótese forte, não como fato.
- **O que transfere da QQQ para o WIN:** o ORB de QQQ funciona em parte por ser ETF com abertura via leilão e com fluxo de varejo e opções 0DTE. O WIN abre antes do à vista (a 1ª barra do à vista às 10:00 BRT pode ser o "opening range" relevante, não a abertura do futuro). Testar as duas âncoras.

### Gaps
- Não encontrei o livro de Crabel (1990) nem estudos formais do "Crabel ORB" com custos; só replicações práticas.
- Não há replicação independente publicada do "Beat the Market" em futuros de índice (ES/NQ/DAX) nem no WIN.
- Não há tabela anual completa do "Beat the Market" (não li o PDF na íntegra); não sei quanto do retorno vem de 2008, 2020 e 2022.

---

## Q3. VWAP, volume profile/Market Profile (POC, value area, initial balance), gap fill e reversão à média intraday

### Takeaway
A evidência é **fraca ou inexistente** em literatura revisada por pares para regras de VWAP-reversion, POC/value area e initial balance em futuros de índice. O VWAP tem evidência indireta como componente de trailing stop/filtro de tendência (Concretum). Gap fill/fade em NQ falha após custos em teste walk-forward recente; a reversão overnight-intraday existe em ações individuais (stat-arb), não como regra simples no futuro.

### Cited Findings
- **Gap Fill Fade em MNQ (2021–2025, OOS, líquido):**

  | Entrada | N | Líquido (pts) | t | Veredito |
  |---|---|---|---|---|
  | 09:30 | 766 | −1,92 | −0,44 | FAIL |
  | 09:45 | 721 | −1,05 | — | FAIL |
  | 10:00 | 721 | −1,43 | — | FAIL |

  Sinais de reversão tipo Ornstein-Uhlenbeck em 5 min também falham; com 60 min, a meia-vida estimada é de cerca de 8 h, maior que o pregão. — [arXiv 2605.04004 (lido no PDF)](https://arxiv.org/abs/2605.04004)
- **Direção do gap como sinal (NQ):** bateu a direção aleatória em só 4 de 24 regras de gap, todas fracas. As regras de gap perdem cerca de 27 bps/dia no quintil de dias mais calmos e ganham cerca de 37 bps no de maior range, mas o range só é conhecido ex post. Ou seja, **o edge de qualquer regra de gap mora nos dias de alta amplitude** (filtro de regime). — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/21814/opening-range-breakout-on-nasdaq-100-futures-pre-registered-replicated-with-real-orders-failed-out-of-sample/)
- **Reversão de gap em ações do S&P 500 (stat-arb):** o gap overnight é mean-reverting, de forma especialmente significativa cerca de 120 min após a abertura; Sharpe de 2,38 após custos. São dados de ações constituintes e modelo de stat-arb, não um gap fade simples no futuro. — [Stübinger & Schneider (JRFM, MDPI)](https://mdpi.com/1911-8074/12/2/51)
- **Overnight drift no ES:** desequilíbrios de ordem no fechamento dos EUA são seguidos de reversões overnight. É mecanismo diferente do gap fill intraday. — [NY Fed Staff Report 917 (Boyarchenko, Larsen & Whelan)](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf)
- **VWAP:** o uso documentado com resultado líquido é como **filtro e trailing stop** no "Beat the Market" (entrada só do lado certo do VWAP; saída quando cruza o VWAP ou a banda). — [IDEAS/RePEc](https://ideas.repec.org/p/chf/rpseri/rp2497.html); [CXO Advisory](https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/)
- **Reversão de fim de dia (end-of-day reversal) em ações individuais:** é distinta do market intraday momentum dos índices, ou seja, no índice prevalece o momentum na última meia hora e não a reversão. — [Baltussen, Da et al. (WP, "EOD")](https://www3.nd.edu/~zda/EOD.pdf) (resumo via busca)

### Inferences
- **Regime:** reversão à média intraday no índice tende a funcionar só em dias de range estreito ("dias de rotação" no jargão de Market Profile). Momentum e rompimento funcionam em trend days. A evidência acima (gap rules ganhando só nos dias de maior range; momentum de Gao mais forte em dias voláteis) sugere que o **classificador de regime/dia vale mais que a regra de entrada**.
- **Volume profile (POC/VA/IB):** é implementável em MQL5 com tick volume ou volume real por preço, a partir de barras de 1 min ou de ticks. É **evidência zero** em literatura revisada; tratar como gerador de hipóteses e validar com deflated Sharpe (Q6).
- **Order flow:** estratégias de "footprint", delta, agressão e book (DOM) exigem order flow (times & trades com agressor, book L2). No MT5/B3, o histórico de ticks traz flags de compra e venda, mas a qualidade e a disponibilidade do book histórico são limitadas. Não há evidência acadêmica de edge líquido para essas regras em WIN.

### Gaps
- Nenhum estudo revisado por pares encontrado sobre VWAP-reversion, bandas de VWAP, POC/value area ou initial balance em futuros de índice com custos.
- Nenhum estudo de gap fill no Ibovespa/WIN.

---

## Q4. Filtros de regime de volatilidade, horário do dia, dia da semana e dias de notícia macro (Copom, payroll, CPI)

### Takeaway
A evidência apoia **condicionar** as estratégias de momentum a dias de alta volatilidade e de anúncio macro (Gao et al.; gamma negativa em Baltussen), e concentrar a execução no fim do pregão (últimos 10–30 min). Para o Brasil, há evidência de reação imediata e persistente do Ibovespa futuro a anúncios, com domínio de anúncios **externos** (EUA). Não encontrei estudos de day-of-week intraday robustos no WIN.

### Cited Findings
- **Gao et al.:** a previsibilidade da 1ª para a última meia hora é maior em dias de alta volatilidade e em recessões. — [Alpha Architect](https://alphaarchitect.com/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/)
- **Baltussen et al.:** o efeito é forte em dias de gamma líquida negativa e insignificante em gamma positiva. A proxy brasileira não está disponível publicamente; a analogia pode ser posição de opções de IBOV e BOVA11 (inferência). — [Alpha Architect](https://alphaarchitect.com/hot-topic-does-gamma-hedging-actually-affect-stock-prices/)
- **Concentração no fim do dia:** a maior parte da previsibilidade da última meia hora vem dos últimos 10 minutos (futuros, 2008–2024). — [Aalto](https://aaltodoc.aalto.fi/items/1011f043-edd1-4cb2-9694-b1216d77561f) (via snippet)
- **Filtro de amplitude:** regras de gap só ganham no quintil de maior range diário. — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/21814/opening-range-breakout-on-nasdaq-100-futures-pre-registered-replicated-with-real-orders-failed-out-of-sample/)
- **Brasil, anúncios macro em alta frequência:** Santos, Garcia & Medeiros (PUC-Rio), out/2008–jan/2011. Anúncios **externos** dominam as variações de preço nos futuros de Ibovespa e de câmbio; as reações são geralmente imediatas e persistentes; há efeitos em volume e bid-ask. — [PUC-Rio TD](https://www.econ.puc-rio.br/uploads/adm/trabalhos/files/td623.pdf); [versão "The High-Frequency Impact of..."](https://www.econ.puc-rio.br/mgarcia/The%20High-Frequency%20Impact%20of.pdf)
- **Surpresas de política monetária:** o Ibovespa cai significativamente na janela do anúncio do Copom diante de surpresas hawkish (SVAR de alta frequência). — [Vieira (Yale)](https://economics.yale.edu/sites/default/files/2025-05/Gabriel%20Thomaz%20Vieira%20-%20Assessing%20Monetary%20Policy%20Surprises%20in%20Brazil.pdf)
- **Copom e volatilidade (dados diários, GARCH):** a política monetária afeta média e volatilidade do Ibovespa. Não é intraday. — [Emerald, ECON-04-2024-0065](https://www.emerald.com/insight/content/doi/10.1108/ECON-04-2024-0065)
- **Padrão horário no WIN (prática):** blogs relatam abertura com maior amplitude e lateralidade no meio do dia, onde sistemas de tendência perdem. É relato de prática, não evidência estatística. — [TraderBot blog](https://blog.traderbot.com.br/setup-para-mini-indice-o-que-muda-no-win/)

### Inferences
- **Filtros com melhor suporte para o robô:**
  1. Volatilidade do dia ou range da 1ª hora relativo ao ATR de 14–20 dias; operar momentum só acima de um percentil.
  2. Janela de execução no fim do pregão do à vista.
  3. Bloqueio ou tratamento especial dos minutos ao redor de payroll/CPI dos EUA (8:30 ET), da abertura de NY e da decisão do Copom (após o fechamento, normalmente às 18:30 BRT, o que afeta o gap do dia seguinte).
  4. Usar como "VIX brasileiro" a vol realizada do próprio WIN, já que o índice de volatilidade da B3 (IVol-BR/S&P/B3 VIX-like) tem dados intraday de acesso limitado no MT5 (inferência).
- **Day-of-week:** sem evidência robusta encontrada; dado o risco de data snooping (Q6), não usar como filtro sem justificativa econômica.

### Gaps
- Não achei estudo de sazonalidade intraday (U-shape de volatilidade/volume) específico do WIN/IND com dados recentes.
- Não achei estudo sobre o efeito de day-of-week intraday no Ibovespa futuro.
- Os horários exatos vigentes do WIN e do à vista em 2026 (inclusive efeitos do horário de verão dos EUA) não foram verificados aqui.

---

## Q5. Estudos brasileiros sobre WIN/IND intraday; lead-lag com S&P 500, dólar (WDO) e DI

### Takeaway
A literatura acadêmica brasileira é antiga e escassa (dados de 2002–2011). Regras de análise técnica intraday no Ibovespa futuro superam o buy-and-hold **antes** de custos; com custos e timing realistas, o ganho cai. O lead-lag EUA→Brasil em minutos existe (Dow Jones lidera o Ibovespa), mas a arbitragem não foi viável após custos (2006–2007). Não encontrei estudo recente de lead-lag WIN×ES, WIN×WDO ou WIN×DI em alta frequência.

### Cited Findings
- **Baptista & Valls Pereira (2008), Revista Brasileira de Finanças 6(2):205–234:** dados tick-by-tick do Ibovespa futuro (BM&F). As regras de análise técnica superam o buy-and-hold em todos os períodos, independentemente da frequência. Custos e timing realistas "can reduce the gain" (não quantificado no resumo). — [RBFin](https://periodicos.fgv.br/rbfin/article/view/1304); [RePEc](https://ideas.repec.org/p/fgv/eesptd/173.html)
- **Guimarães, Araújo & Barbedo (2011), RAC 15(5):918–930, "É possível bater o Ibovespa com operações de análise técnica no mercado futuro?":** minicontratos de Ibovespa futuro, dados intradiários de 5 min, 2006–2010. Os resultados sugerem violação da eficiência na forma fraca no período. — [SciELO](https://www.scielo.br/j/rac/a/GnJxbhfNGcgMFYvxSPr7wYp/); [DOAJ](https://doaj.org/article/97dd4dab66834390a13904cc41e21e83)
- **Saffi (2003), RBE, "Análise Técnica: Sorte ou Realidade?":** teste de habilidade preditiva de regras técnicas no Ibovespa futuro. — [RBE/FGV](https://periodicos.fgv.br/rbe/article/download/865/122/369) (resultado não lido em detalhe)
- **TCC sobre WINFUT (Unipampa):** as estratégias técnicas intraday no WINFUT "requerem calibração rigorosa e apresentam menor robustez" que o buy-and-hold; os custos de corretagem e emolumentos importam. — [Unipampa](https://repositorio.unipampa.edu.br/bitstreams/82706f83-804f-40c4-8d01-0d8bb372d1fa/download)
- **Lead-lag EUA→Brasil (1 min, jul/2006–set/2007):** os retornos do Ibovespa são em grande parte explicados por movimentos do Dow Jones alguns minutos antes; a arbitragem baseada nesse efeito não foi viável após custos. — [BBR (artigo)](https://bbronline.com.br/index.php/bbr/article/download/397/609); [UnB repositório](https://repositorio.unb.br/bitstream/10482/14611/1/ARTIGO_TestandoExistenciaEfeitos.pdf); [ResearchGate](https://www.researchgate.net/publication/30865265_Testando_a_Existencia_de_Efeitos_Lead-Lag_entre_os_Mercados_Acionarios_Norte-Americano_e_Brasileiro)
- **Contexto:** os futuros do S&P lideram o índice à vista em minutos (Kawaller, Koch & Koch, 1987, de 20 a 45 min na época), e o lead-lag encolheu com o tempo à medida que a tecnologia de trading evoluiu. — [arXiv 2312.10084 (decadal lead-lag NYSE)](https://arxiv.org/pdf/2312.10084)
- **Microestrutura de anúncios:** anúncios externos dominam os futuros de Ibovespa e de dólar (reação imediata e persistente). — [PUC-Rio](https://www.econ.puc-rio.br/uploads/adm/trabalhos/files/td623.pdf)
- **Parâmetros do contrato:** WIN com ponto = R$ 0,20; margem mínima citada de R$ 155/contrato desde 02/02/2026 (fonte secundária). — [B3 Bora Investir](https://borainvestir.b3.com.br/tipos-de-investimentos/renda-variavel/derivativos/o-que-e-mini-indice-win-e-por-que-ele-atrai-quem-esta-comecando-no-day-trade/)

### Inferences
- **Lead-lag ES→WIN:** em 2026 é provavelmente de segundos, não de minutos, ou seja, é território de HFT/colocation e fora do alcance de um EA de varejo no MT5 com latência de dezenas a centenas de ms.
  - Uso realista: **filtro de direção/regime** (ex.: não comprar WIN contra o ES em queda forte no dia; usar r_ROD do ES como covariável), não arbitragem.
- **WDO e DI:** a correlação negativa intraday WIN×WDO é amplamente citada na prática, mas não encontrei estudo que mostre poder **preditivo** (lead) após custos.
  - Usar como filtro de confirmação requer dados simultâneos de ambos no MT5 (viável: os símbolos estão na mesma corretora).

### Gaps
- Nenhum estudo acadêmico pós-2015 encontrado sobre estratégias intraday no WIN/IND com custos atuais (corretagem zero em muitas corretoras, emolumentos B3, slippage).
- Nenhum estudo de lead-lag de alta frequência WIN×ES, WIN×WDO ou WIN×DI1 encontrado.
- Não verifiquei o texto completo de RAC 2011 e RBFin 2008 (números de retorno líquido).

---

## Q6. Decaimento/crowding e data snooping (Bailey, Borwein, López de Prado; Harvey, Liu & Zhu)

### Takeaway
Replicações recentes mostram o padrão típico: **edge bruto reproduz, edge líquido some**; desempenho dependente de época (ORB negativo em 2015–2017, positivo em 2016–2023); e falha OOS em teste pré-registrado. O momentum intraday de mercado (Baltussen) é a exceção: não decaiu até 2020 e persiste até 2024 em futuros, mas com edge fino. Para um robô no WIN, o protocolo mínimo é pré-registrar, usar walk-forward, comparar contra direção aleatória, aplicar deflated Sharpe ou t > 3 e testar em ticks reais.

### Cited Findings
- **Harvey, Liu & Zhu (2016), "...and the Cross-Section of Expected Returns", RFS 29(1):5–68:** com centenas de fatores testados, o limiar de t-stat deve ser elevado para cerca de 3,0. — [RFS/DOI](https://doi.org/10.1093/rfs/hhv059)
- **Bailey, Borwein, López de Prado & Zhu (2014), "Pseudo-Mathematics and Financial Charlatanism", Notices of the AMS 61(5):** backtests de muitas variantes sem controle de multiplicidade geram overfitting quase certo. — [AMS](https://www.ams.org/notices/201405/rnoti-p458.pdf)
- **Bailey & López de Prado (2014), "The Deflated Sharpe Ratio":** corrige o Sharpe pelo número de tentativas, pela não normalidade e pelo tamanho da amostra. — [SSRN 2460551](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551)
- **Aplicação prática do DSR:** o ORB em NQ com 51 variantes teve DSR de 0,83 (< 0,95) e falhou OOS. — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/21814/opening-range-breakout-on-nasdaq-100-futures-pre-registered-replicated-with-real-orders-failed-out-of-sample/)
- **Decaimento por época no ORB:** negativo em 2015–2017 em todos os 5 índices; OOS 2021–2026 com no máximo +0,06R em NQ. — [MQL5 blog](https://www.mql5.com/en/blogs/post/776235)
- **Falsificação sistemática:** 0 de 14 famílias de sinais OHLCV passam em MNQ 2021–2025 sob critérios rígidos; o problema dominante é que o edge bruto fica abaixo da fricção. — [arXiv 2605.04004](https://arxiv.org/abs/2605.04004)
- **Persistência do market intraday momentum:** significativo em 1974–1999 e em 2000–2020. — [Baltussen et al. PDF](https://academicweb.nd.edu/~zda/intramom.pdf)
- **Persistência até 2024:** padrão ainda presente em 2008–2024, mas a maioria das estratégias seria inviável após custos. — [Aalto](https://aaltodoc.aalto.fi/items/1011f043-edd1-4cb2-9694-b1216d77561f)
- **R² fora da amostra:** o sinal só da 1ª meia hora tem R² OOS negativo (−1,40%) em equity futures, enquanto r_ROD mantém 2,77%. É um alerta para quem implementa o Gao et al. "literal". — [Baltussen et al. PDF](https://academicweb.nd.edu/~zda/intramom.pdf)

### Inferences
- **Protocolo recomendado para o robô WIN:**
  1. Escrever a regra e as métricas antes de rodar.
  2. Contar **todas** as variantes testadas no MT5 Strategy Tester (o otimizador genético infla muito o número de tentativas) e aplicar DSR.
  3. Benchmark contra direção aleatória com o mesmo stop/alvo/horário.
  4. Walk-forward com ao menos 3 anos OOS e checagem de estabilidade por ano.
  5. Custos realistas: emolumentos B3 + corretagem + 1 tick de slippage em ordens stop/mercado; dados "real ticks".
  6. Exigir t líquido > 2 (idealmente > 3).
- **Crowding no WIN:** o WIN é dominado por varejo e robôs. Setups populares (rompimento da abertura, 9.x, VWAP) são amplamente conhecidos no Brasil, o que sugere risco de crowding e de stop hunting nos níveis óbvios (inferência, sem estudo).

### Gaps
- Não encontrei medida direta de crowding ou decaimento em estratégias intraday no WIN.

---

## Q7. Ranking consolidado das famílias (força da evidência, aplicabilidade ao WIN/MQL5)

### Takeaway
1. Market intraday momentum (r_ROD → última meia hora), **mais forte**.
2. Momentum intraday com "noise area" + VWAP trailing (Concretum), **moderada**.
3. ORB de 5 min, **fraca líquida**.
4. Filtros de regime (vol/range, dias de notícia): **moderada como filtro, não como estratégia**.
5. Gap fill/fade simples: **negativa** em NQ.
6. VWAP-reversion, volume profile/Market Profile (POC/VA/IB): **sem evidência formal**.
7. Lead-lag ES/WDO/DI para arbitragem: **inviável para varejo**; útil só como filtro.

### Cited Findings
- **#1 Market intraday momentum.** Mais de 60 futuros, 46 anos, t ≈ 7, Sharpe bruto de 1,07–1,73 em equity futures; presente em ES, NQ e DAX; mecanismo de gamma hedging; Sharpe positivo no ES com 1 tick de custo.
  - Parâmetros: sinal = retorno do fechamento anterior (ou abertura) até 30 min antes do fechamento; trade na última meia hora; holding de cerca de 30 min; 1 trade/dia; só OHLC.
  - Falhas: R² muito baixo, sensibilidade a custos, reversão nos dias seguintes, ausência de teste no Brasil. — [Baltussen et al. PDF](https://academicweb.nd.edu/~zda/intramom.pdf); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0304405X21001598)
- **#2 Noise area + VWAP.** Sharpe de 1,33 líquido, 19,6% a.a., SPY 2007–2024, só dos autores.
  - Parâmetros: lookback de 14 dias; checagem em intervalos de 30 min; VWAP como trailing; zerado no fechamento; holding de horas.
  - Falhas: um ativo, sem replicação independente em futuros, MDD de cerca de 25%. — [IDEAS/RePEc](https://ideas.repec.org/p/chf/rpseri/rp2497.html); [CXO](https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/)
- **#3 ORB de 5 min.** Bruto de +0,12–0,13R em NQ/SPX/DAX; líquido ≈ 0; OOS 2015–2019 negativo em NQ; acerto de cerca de 20–24%, com o lucro concentrado em poucos trades.
  - Parâmetros: 1º candle de 5 min; stop no extremo oposto; alvo de 10R ou fechamento.
  - Falhas: custo do tamanho do edge, viés de fill em barras de 1 min, dependência de época. — [MQL5 blog](https://www.mql5.com/en/blogs/post/776235); [QuantConnect](https://www.quantconnect.com/forum/discussion/21814/opening-range-breakout-on-nasdaq-100-futures-pre-registered-replicated-with-real-orders-failed-out-of-sample/); [arXiv 2605.04004](https://arxiv.org/abs/2605.04004)
- **#5 Gap fade.** MNQ OOS de −1,05 a −1,92 pts líquidos por trade, t < 0,5. — [arXiv 2605.04004](https://arxiv.org/abs/2605.04004)
- **Evidência brasileira.** Há edge de AT intraday no Ibovespa futuro antes de custos (dados até 2010), que diminui com custos. — [RBFin 2008](https://periodicos.fgv.br/rbfin/article/view/1304); [RAC 2011](https://www.scielo.br/j/rac/a/GnJxbhfNGcgMFYvxSPr7wYp/)

### Inferences
- **Arquitetura sugerida para o robô** (inferência a partir do conjunto):
  - (a) Núcleo de momentum de fim de dia (#1) ou noise area + VWAP (#2), ambos de baixa frequência, o que reduz o peso do custo.
  - (b) Filtro de regime por volatilidade e range relativo ao ATR.
  - (c) Bloqueio em janelas de notícia (payroll/CPI 8:30 ET, abertura de NY, véspera e dia seguinte do Copom).
  - (d) Validação com real ticks, DSR e benchmark aleatório.
- **Requisitos de dados:** nada disso exige order flow. Volume profile e VWAP usam o volume real do WIN, que o MT5 fornece. Delta, agressão e book exigem order flow e ficam fora da evidência disponível.
- **Expectativa realista:** Sharpe líquido baixo (< 1) e longos períodos sem edge. Qualquer backtest de WIN com Sharpe > 2 em estratégia simples de OHLC deve ser tratado como suspeito de overfitting ou de viés de fill.

### Gaps
- Nenhuma das famílias #1–#3 foi testada publicamente no WIN/IND com custos; o ranking transfere evidência de ES/NQ/DAX/SPY.
- Não encontrei Quantpedia ou outra fonte secundária com estatísticas específicas para Ibovespa intraday.
