# Leitura de "big players" no WIN e dados públicos de participantes da B3 como filtros diários (estado em dez/2026)

Nota de método: cerca de 17 chamadas de busca/leitura. Os documentos primários da B3 (Comunicados Externos 001/2025-VTEC e 007/2025-VTEC, notícias da B3 de 2022 e 2024) foram lidos na íntegra, com o texto extraído dos PDFs. A fonte da Nelogica (Times & Trades) devolveu HTTP 403 e só foi vista como resumo de busca. Onde um ponto vem do meu conhecimento prévio e não foi verificado nesta sessão, isso está marcado explicitamente.

## 1. Detecção intradiária de grandes participantes a partir de Times & Trades (sem ID de corretora)

### Takeaway
Os sinais de fluxo de agressão e desequilíbrio de ordens (OFI, saldo de agressão, lotes grandes, varreduras) têm poder preditivo comprovado, mas só em horizontes muito curtos (segundos a cerca de 2 minutos) nos estudos com futuros de índice. O VPIN é contestado. Não encontrei evidência acadêmica específica do WIN/B3 de que "lote grande", "rastro" ou detecção de algoritmos TWAP/VWAP prevejam retornos em horizontes úteis a um robô de varejo. Use esses sinais como filtro de contexto ou de execução, não como alfa autônomo.

### Cited Findings
- Em futuros de farelo de soja, o fluxo de ordens dos 10 segundos anteriores ("prior 10-second order flow information") previu a variação de preço até 90 segundos à frente. O OFI carregou mais informação que as medidas alternativas comparadas — [Liverpool repository, Order Book Imbalance (2021)](https://livrepository.liverpool.ac.uk/3189553/7/Manuscript_%20Order%20Book%20Imbalance%20Accepted%202021.pdf)
- Nos futuros de índice CSI 300 (China), o poder preditivo do OFI se mantém robusto dentro de um horizonte de 2 minutos e diverge além disso. O sinal se concentra em horizontes muito curtos — [arXiv 2505.17388](https://arxiv.org/pdf/2505.17388)
- Um estudo de 2025 com o E-mini S&P 500 constrói o OFI a partir do melhor bid/offer em base de 1 segundo, seguindo o modelo de Cont, Kukanov e Stoikov, que liga o desequilíbrio de fluxo a variações de preço de curto horizonte. O estudo também trata de efeitos de notícias macro — [arXiv 2508.06788](https://arxiv.org/pdf/2508.06788)
- O VPIN, proposto por Easley, López de Prado e O'Hara como medida de "toxicidade" de fluxo, prevê volatilidade de curto prazo induzida por toxicidade, segundo seus autores — [NYU Stern, con_035928](https://www.stern.nyu.edu/sites/default/files/assets/documents/con_035928.pdf). Trabalhos posteriores contestam esse resultado: um conclui que o TR-VPIN não é um preditor útil de volatilidade futura, e outro que o VPIN não capta toxicidade. A divergência depende do esquema de classificação de trades usado — [CREATES rp11_50](https://repec.econ.au.dk/repec/creates/rp/11/rp11_50.pdf); [CREATES rp13_43](https://repec.econ.au.dk/repec/creates/rp/13/rp13_43.pdf)
- Na B3, o lado agressor de cada negócio vem da própria bolsa (resumo da ajuda da Nelogica sobre Times & Trades). Não é preciso inferi-lo com Lee-Ready/tick rule, como em mercados americanos — [Nelogica – Times & Trades](https://ajuda.nelogica.com.br/hc/pt-br/articles/360054569632-Times-Trades) (página com 403 nesta sessão; informação do snippet de busca)
- A mesma página da Nelogica menciona o mecanismo RLP (Retail Liquidity Provider), em que o intermediário pode ser a contraparte do negócio. Assim, parte do fluxo de varejo aparece com a própria corretora como contraparte — [Nelogica – Times & Trades](https://ajuda.nelogica.com.br/hc/pt-br/articles/360054569632-Times-Trades) (snippet). Segundo o ofício da B3 de 2019 sobre o RLP, os negócios são divulgados no market data imediatamente após o fechamento — [B3 OC 019/2019-VOP](https://www.b3.com.br/data/files/91/32/1A/FF/B534B610F94E03B6AC094EA8/OC%20019-2019-VOP%20%20RLP-V9%20-%2020190503%20limpo_REVISADO%20(003)_ANEXO_FORMATADO_R.pdf)
- Grandes lotes podem ser executados fora do book central, nas ferramentas da B3 para grandes lotes (Midpoint Order Book, Book of Block Trade, RFQ). Essas ferramentas existem para "prevenir a divulgação prévia das ofertas ao mercado", e as ofertas Midpoint não são divulgadas no market data — resumo de busca sobre [B3 OC 036/2026-VPC Soluções de Grandes Lotes](https://www.b3.com.br/data/files/A8/45/AC/2B/34D3F910D4FBC3F9AC094EA8/OC%20036-2026-VPC%20SOLUCOES%20DE%20GRANDES%20LOTES_PT.pdf). Os ofícios citados tratam de ações, FII e ETF; não verifiquei se valem para o WIN. O RFQ será descontinuado em 01/07/2026 — [B3 OC 027/2026-VPC](https://www.b3.com.br/data/files/7D/81/5A/1E/0D5FE910ADC36BE9AC094EA8/OC%20027-2026-VPC%20OC%20DESCONTINUACAO%20RFQ_PT.pdf)
- Leilões de fechamento na B3: Cabral e Matsushita (Brazilian Review of Finance, cerca de 2026) estudam como os desequilíbrios de ordens moldam a formação de preço no call de fechamento, com dados intradiários de 379 ações. É evidência de que o fluxo agregado importa no fim do pregão, mas o estudo é sobre ações e não separa estrangeiros — [RBFin, Cabral & Matsushita](https://periodicos.fgv.br/rbfin/article/download/97897/91115/231150)

### Inferences
- O que um robô MT5 consegue medir só com ticks do WIN (preço, volume, flag de agressão compra/venda):
  1. Saldo de agressão (delta) cumulativo e por barra.
  2. Tamanho médio por negócio em janelas móveis. Um z-score alto indica lotes acima do normal; no WIN, o "normal" é muito pequeno por causa do varejo.
  3. Clusters: N negócios do mesmo lado em menos de X ms, ou vários níveis de preço consumidos no mesmo timestamp ("sweep"). Nesse caso, a agregação por timestamp e lado reconstrói a ordem-mãe.
  4. Comparação com o IND (contrato cheio). Lotes grandes no IND tendem a ser institucionais, e o WIN segue o IND por arbitragem. Isso é inferência, não verificado.
  5. VWAP diário e VWAP ancorada (abertura, máxima/mínima do dia anterior, evento macro) como referências de execução. A ideia de que "instituições executam contra VWAP" vem da literatura de execução ótima; não encontrei teste específico de VWAP como suporte/resistência no WIN.
- A detecção de TWAP/VWAP (fatias de tamanho constante em intervalos regulares) é viável por periodicidade de lote e tempo. Não encontrei estudo que mostre ganho preditivo dela no WIN.
- Como a evidência de OFI se concentra em menos de 2 minutos, o custo (corretagem, emolumentos, spread de 5 pontos, slippage) tende a consumir o sinal se usado sozinho para entrada. O uso mais defensável é como filtro de direção ou de "não operar contra fluxo forte".

### Gaps
- Não encontrei estudo acadêmico com dados do WIN/IND que teste lote grande, saldo de agressão ou VWAP como preditores de retorno. Também não encontrei estudo sobre "rastro"/footprint fora de fontes de prática.
- O artigo original de Cont, Kukanov e Stoikov (2014, Journal of Financial Econometrics) não apareceu na busca; os resultados acima vêm de trabalhos que o citam.
- Não foi possível ler a página da Nelogica (403) para confirmar exatamente quais mercados não mostram "players".

## 2. Identificação de corretoras ("saldo de agressão por corretora") – Profit vs MT5 e mudanças de política da B3

### Takeaway
A identificação de corretora no Times & Trades é um recurso de plataformas como o Profit (Nelogica), que recebem o feed da B3 com os códigos dos participantes. Não encontrei nenhum comunicado da B3, até dez/2026, que tenha eliminado ou anonimizado a divulgação de corretoras nos negócios do WIN. O MT5 padrão não expõe esse campo por API. Não encontrei fonte confiável sobre uma mudança chamada "corretora anônima".

### Cited Findings
- Buscas focadas em ofícios e comunicados da B3 ("corretora anônima", "agente anônimo", "deixa de divulgar código de corretora") não retornaram norma que altere a identificação de corretoras no market data de derivativos. Os resultados foram documentos genéricos: Regulamento e MPO de Negociação, guias de cadastro e Política Comercial de Market Data — [B3 MPO de Negociação](https://www.b3.com.br/data/files/BB/E3/C9/1F/2EDFA9105B12E5A9AC094EA8/MPO%20de%20Negociacao%20da%20B3.pdf); [B3 Política Comercial de Market Data v3.0.4.1 (15/10/2024)](https://b3.com.br/data/files/6D/77/9D/65/0AB929106EEC8429AC094EA8/Politica%20Comercial%20de%20Market%20Data%20v3.0.4.1.pdf)
- O MPO de Negociação teve versões novas em 03/11/2025 (ofertas RLP, OC 045/2025-VNC) e em 08/12/2025. Os snippets não mostram mudanças sobre identificação de corretoras — [B3 OC 045/2025-VNC](https://www.b3.com.br/data/files/2B/A0/CB/3B/6373A910F51990A9AC094EA8/OC%20045-2025-VNC%20ALTERACOES%20NO%20MANUAL%20DE%20PROCEDIMENTOS%20OPERACIONAIS%20DE%20NEGOCIACAO%20DA%20B3%20OFERTA%20RLP_PT.pdf)
- Segundo a ajuda da Nelogica, a informação de players de certos mercados (commodities) não é reportada à B3 e por isso não chega ao Profit — [Nelogica – Times & Trades](https://ajuda.nelogica.com.br/hc/pt-br/articles/360054569632-Times-Trades) (snippet; página com 403)
- A Política Comercial de Market Data da B3 (2024) veda a divulgação em tempo real em sites sem controle de acesso, salvo contratação específica. Isso importa se o robô ou um serviço redistribuir dados — [B3 Política Comercial de Market Data v3.0.4.1](https://b3.com.br/data/files/6D/77/9D/65/0AB929106EEC8429AC094EA8/Politica%20Comercial%20de%20Market%20Data%20v3.0.4.1.pdf)
- Conhecimento prévio, não re-verificado nesta sessão: a estrutura `MqlTick` do MQL5 tem time, bid, ask, last, volume, time_msc, flags (TICK_FLAG_BUY/SELL etc.) e volume_real, sem campo de corretora compradora ou vendedora — [MQL5 docs – MqlTick](https://www.mql5.com/en/docs/constants/structures/mqltick)

### Inferences
- Para um robô em MT5, o "fluxo por corretora" (BTG, XP, UBS, Morgan, Goldman etc.) não está disponível nativamente. As alternativas seriam:
  - rodar o Profit em paralelo e exportar os dados, por exemplo pela DLL ou API ProfitDLL da Nelogica, que é produto pago (não verificado nesta sessão);
  - contratar um feed UMDF/market data de um vendor credenciado da B3.
  Ambos implicam custo e licenciamento de market data.
- Mesmo com ID de corretora, uma corretora agrega muitos clientes, e grandes players podem usar várias corretoras, DMA e ferramentas de bloco. A atribuição "corretora X = player Y" é ruidosa. Não encontrei evidência acadêmica de que o saldo por corretora preveja retornos do WIN.

### Gaps
- Não confirmei se houve alguma mudança de 2023 a 2026 na divulgação de códigos de corretora no feed UMDF de derivativos. Nenhuma fonte primária encontrada; o próximo passo seria consultar o catálogo de mensagens UMDF e os ofícios VTEC/VNC no site de normativos da B3.
- Não verifiquei a documentação atual da ProfitDLL (custo, campos de agente).
- Não verifiquei se alguma corretora brasileira de MT5 expõe códigos de agente via símbolos customizados ou plugins.

## 3. Dados públicos da B3 por tipo de investidor (posições em aberto, participação, fluxo estrangeiro): onde, formato, defasagem, mudanças

### Takeaway
A antiga página "Contratos em aberto – por tipo de participante", com a posição de estrangeiros, institucionais e PF em IND/WIN, DOL/WDO e DI, foi desativada em 06/04/2025. O dado migrou para o Boletim Diário do Mercado (BDM), tabela "Participação dos Investidores", com os contratos "agrupados por negociação". Em 15/12/2025 o BDM foi reorganizado em quatro capítulos (Renda Fixa, Renda Variável, Derivativos, Outros Dados). A página "Dados Públicos" foi desativada em 19/01/2026, e seus arquivos (incluindo "Posições em Aberto em Derivativos – Listado") passaram para o BDM. A participação no mercado à vista sai com D+2. Agregadores indicam D-1 para dólar e índice futuro. Robôs devem tratar esses dados como filtro diário defasado, não como sinal intradiário.

### Cited Findings
**Mudança 1 (06/04/2025): fim da página "por tipo de participante"**
- O Comunicado Externo 001/2025-VTEC (27/03/2025) anuncia que, a partir de 06/04/2025, serão redirecionadas as páginas de dados de Derivativos e Taxa de Juros — [B3 CE 001/2025-VTEC](https://b3.com.br/data/files/21/81/6F/14/699D59109B3D0D59AC094EA8/CE%20001-2025-%20VTEC%20-%20Informativo%20sobre%20alteracao%20de%20dados%20em%20paginas%20do%20site%20B3_26032025_REVISADO52.pdf). Pelo anexo:
  - "Derivativos – Contratos em aberto – Vencimento/Série – Tipo de participante" (URL desativada: https://www.b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/market-data/consultas/mercado-de-derivativos/contratos-em-aberto/por-tipo-de-participante/) passa ao Boletim Diário de Mercado, capítulo "Indicadores e Informativos", tabela "Participação dos Investidores". Observação de layout: "Contratos foram agrupados por negociação".
  - "Contratos em aberto – Tipo de contrato" passa ao arquivo de Dados Públicos "Posição em Aberto em Derivativos (Listado)", sem alteração de layout.
  - A Taxa de Juros de Referência (DI1) vai para o BDM, tabela "Indicadores Econômicos – DI1".
- A versão em inglês ainda aparece indexada ("Open interest – by type of member"); provavelmente é legado — [B3 EN open interest by type of member](https://www.b3.com.br/en_us/market-data-and-indices/data-services/market-data/reports/derivatives-market/open-interest/by-type-of-member)

**Mudança 2 (2022): participação de investidores só no BDM**
- Notícia de 13/12/2022: os dados de participação dos investidores passaram a sair somente no BDM, vigente "a partir de 05/12/2022". Os dados cobrem compras, vendas e % do volume por investidores institucionais, instituições financeiras, estrangeiros, pessoas físicas e outros.
  - Caminho: b3.com.br > Acesso Rápido > Boletim Diário > Indicadores e Informativos > Participação dos Investidores.
  - Formatos: tela, PDF e CSV. Há histórico de 20 dias e acumulado mensal do mês anterior por tipo de mercado.
  - Defasagem: o BDM do dia 8 traz participação acumulada até o dia 6 (D+2).
  - Fonte: [B3 notícia 2022](https://www.b3.com.br/pt_br/noticias/dados-de-participacao-de-investidores-da-b3-passa-a-ser-disponibilizado-somente-no-boletim-diario-do-mercado.htm)
- A página "Dados de mercado" da B3 informa volume e número de negócios em D+1, e participação dos investidores e movimentação dos estrangeiros em D+2. Fevereiro e março de 2025 foram republicados em 25/03/2025 — [B3 dados de mercado](https://b3.com.br/pt_br/market-data-e-indices/servicos-de-dados/market-data/consultas/mercado-a-vista/dados-de-mercado/) (via snippet)

**Mudança 3 (29/03/2024): outras páginas de derivativos**
- Desde 29/03/2024, várias páginas de derivativos (contratos em aberto por vencimento/série em futuros, opções e termo; resumo estatístico de swap e termo de balcão) só estão no BDM. A notícia não menciona posição por tipo de investidor — [B3 notícia 27/02/2024](https://www.b3.com.br/pt_br/noticias/desativacao-de-paginas-e-retirada-de-dados-derivativos.htm)

**Mudança 4 (15/12/2025 e 19/01/2026): BDM unificado**
- O Comunicado Externo 007/2025-VTEC (13/11/2025) estabelece:
  - A partir de 15/12/2025, o BDM e a página de Dados Públicos são unificados, e os capítulos passam a ser Renda Fixa, Renda Variável, Derivativos e Outros Dados.
  - O BDM passa a publicar os arquivos antes em Dados Públicos: Cadastro de Instrumentos, Cenários de Margem, Negócios Consolidados do Pregão, Negócios Consolidados After Market, Negócio a Negócio e Posições em Aberto em Derivativos – Listado. Este último fica em Derivativos > Derivativos de bolsa > "Posições em aberto".
  - As tabelas "Participação dos investidores" e "Participação dos investidores mensal" ficam em Renda Variável > Indicadores e informativos.
  - A página de Dados Públicos foi desativada em 19/01/2026.
  - Contato da equipe de dados: dataservices@b3.com.br.
  - Fonte: [B3 CE 007/2025-VTEC](https://www.b3.com.br/data/files/28/C7/3A/11/33F7A9105B12E5A9AC094EA8/CE%20007-2025-VTEC%20MELHORIAS%20NO%20ACESSO%20AOS%20DADOS%20NO%20SITE%20B3_PT.pdf)
- Os PDFs do BDM são servidos por URL previsível, no padrão `https://arquivos.b3.com.br/bdi/download/bdi/AAAA-MM-DD/BDI_<capítulo>_AAAAMMDD.pdf`. Exemplo: BDI_02-3_20260717.pdf é o capítulo "Maiores oscilações" de 17/07/2026, gerado com jsPDF — [B3 BDI 17/07/2026](https://arquivos.b3.com.br/bdi/download/bdi/2026-07-17/BDI_02-3_20260717.pdf). Não identifiquei o código de arquivo da tabela "Participação dos investidores".

**Arquivo de posições em aberto por contrato (sem tipo de investidor)**
- O arquivo público "Posição em Aberto em Derivativos (Listado)" traz posições em aberto por instrumento. O layout está documentado em PDF — [B3 DerivativesOpenPositionFile](https://www.b3.com.br/data/files/78/01/D1/8B/E94C4810F534EB48AC094EA8/DerivativesOpenPositionFile.pdf); [versão 2023](https://b3.com.br/data/files/1E/D1/BA/58/C841B810E9C1AAA8AC094EA8/DerivativesOpenPositionFile%202023.pdf)

**Dados pagos (DataWise+)**
- O DataWise+ da B3 permite ver a distribuição da posição em aberto por valor ou quantidade de contratos, por categoria de investidor, participante ou instrumento. É serviço contratado — [B3 DataWise – Available data](https://www.b3.com.br/en_us/market-data-and-indices/data-services/datawise/available-data/) (snippet)

**Agregadores (download automatizável)**
- Dados de Mercado: relatório de fluxo por tipo de investidor (à vista), atualizado conforme a divulgação da B3, com histórico desde 2010 via API — [dadosdemercado.com.br/fluxo](https://www.dadosdemercado.com.br/fluxo)
- Insights de Mercado: saldo diário do estrangeiro (grátis), "dado oficial da B3, publicado com 2 pregões de defasagem" — [insightsdemercado.com.br/fluxo](https://insightsdemercado.com.br/fluxo)
- Novinvest: fluxo de capital estrangeiro. A última informação é D-2, "exceto para dólar e índice futuro (D-1)" — [Novinvest](https://novinvest.com.br/fluxo-de-capital-estrangeiro/)
- Carteira Fundos: fluxo estrangeiro, institucional e PF — [carteirafundos.com/investment-flow](https://carteirafundos.com/investment-flow)
- Acionista (jun/2025): define o fluxo diário no índice futuro como o saldo líquido de contratos (cheio + mini) multiplicado pelo ajuste do dia, com fonte Necton/B3. Isso indica que dados de derivativos por tipo de investidor continuam sendo publicados após abril de 2025 — [Acionista, Fluxo Estrangeiro 05/06/2025](https://acionista.com.br/wp-content/uploads/2025/06/Fluxo-Estrangeiro-05-06-2025.pdf)
- A imprensa continua reportando saldos diários de estrangeiros em derivativos de dólar em nov/2026, por exemplo compras de R$ 3,75 bi em dólar futuro em 19/11/2026 — [Mix Vale, 24/11/2026](https://www.mixvale.com.br/2026/11/24/estrangeiros-de-leo-molini-compram-r-375-bi-em-dolar-futuro-na-b3/)

**Qualidade e revisões dos dados**
- Desde 31/03/2022, a B3 exclui empréstimo de ativos do fluxo estrangeiro e revisou os dados de 2020 a 2022 — [B3 mudança na metodologia](https://www.b3.com.br/pt_br/noticias/mudanca-na-metodologia-de-dados.htm). Segundo a Bloomberg Línea, o erro inflava o saldo estrangeiro de 2022 em cerca de R$ 27 bi — [Bloomberg Línea](https://www.bloomberglinea.com/br-pt/erro-da-b3-infla-saldo-de-investimento-estrangeiro-em-r-27-bi-em-2022/)
- Ofertas primárias (IPO/follow-on) usam dados de liquidação em base D+2 — [B3 dados do fluxo de investimento estrangeiro](https://www.b3.com.br/pt_br/noticias/dados-do-fluxo-de-investimento-estrangeiro.htm) (snippet)

**Valores descritivos (sem evidência preditiva)**
- Em ago/2024, estrangeiros estavam comprados em cerca de 120 mil contratos de índice futuro — [Forbes Brasil](https://forbes.com.br/manchete-2/2024/08/estrangeiros-nao-estao-tao-pessimistas-com-a-bolsa-quanto-parece/)
- Matéria antiga, sem data clara no snippet: estrangeiros vendidos perto de 165 mil contratos em Ibovespa futuro, com fundos locais comprados em 158.888 — [Seu Dinheiro](https://www.seudinheiro.com/2018/mercados/estrangeiro-vira-a-mao-e-esta-vendido-em-ibovespa-futuro/)
- Em 2025, estrangeiros responderam por 62% do volume à vista. Institucionais locais venderam cerca de R$ 46,6 bi e estrangeiros compraram cerca de R$ 25,5 bi — [Rio Times](https://www.riotimesonline.com/foreign-trading-drove-brazils-stock-volume-in-2025-as-local-institutions-sold/)

### Inferences
- Pipeline diário sugerido para o robô:
  1. Após o fechamento (ou na manhã seguinte), baixar do BDM a tabela "Participação dos investidores" (CSV) e o arquivo "Posições em aberto" (derivativos).
  2. Calcular a variação da posição líquida de estrangeiros no índice futuro (IND + WIN/5, em equivalentes de contrato cheio) e o saldo à vista (D+2).
  3. Usar o resultado como regime: por exemplo, só permitir compras quando estrangeiros aumentam posição comprada há N dias. A regra deve ser validada por backtest.
- "Contratos agrupados por negociação" (CE 001/2025) sugere que o BDM agrupa mercadorias por família (índice cheio + mini?) e não por ticker. A série histórica pré-abril/2025 da página antiga pode não ser diretamente comparável com a nova. Isso precisa ser checado no CSV.
- Automação e permissão: não encontrei termos de uso explícitos sobre scraping do BDM. A B3 publica por URL estável, e os dados de fim de dia são públicos. A restrição clara da Política Comercial de Market Data é sobre redistribuição em tempo real, não sobre consumo próprio de dados de fim de dia. Recomenda-se confirmar com dataservices@b3.com.br.

### Gaps
- Não consegui abrir a tabela atual "Participação dos investidores" do BDM (dez/2026). Não confirmei:
  - se ela traz posições em aberto (estoque) ou só volume negociado por tipo de investidor em derivativos;
  - se separa IND de WIN;
  - em que horário é publicada.
- Não encontrei o horário exato de publicação diária do BDM nem o código do capítulo/arquivo da participação dos investidores.
- Não encontrei termos de uso formais sobre download automatizado do site da B3.

## 4. Evidência de que fluxo e posição de investidores estrangeiros preveem retornos do Ibovespa (acadêmico)

### Takeaway
A literatura brasileira encontra relação contemporânea positiva entre fluxo estrangeiro e retornos do Ibovespa, e comportamento de "trend chasing" ou feedback, com estrangeiros comprando após altas. Uma linha de estudos aponta o estrangeiro como o único grupo correlacionado também com retornos futuros. Os modelos mensais, porém, não são adequados para previsão. Não encontrei estudo que teste a posição de estrangeiros em índice futuro como preditor do Ibovespa ou do WIN.

### Cited Findings
- Meurer (2022), Brazilian Review of Finance 20(3), pp. 50–78: dados mensais de 2003 a 2018. Fluxo de portfólio estrangeiro (balanço de pagamentos), expectativas Focus e commodities "help to explain the returns". Nos testes de causalidade de Granger:
  - a Selic passada e as expectativas de Selic ajudam a explicar o Ibovespa;
  - os retornos da bolsa antecipam volume, commodities, câmbio, inflação, risco-país e VIX;
  - choques de fluxo estrangeiro (ações e renda fixa) e do S&P 500 têm efeito positivo, mas temporário, sem efeito permanente no nível do índice;
  - a participação estrangeira no volume ficou perto de 50% entre 2014 e 2018.
  - Fonte: [RBFin – Meurer 2022](https://periodicos.fgv.br/rbfin/article/download/85468/82738/200073)
- Meurer cita Gonçalves Jr. e Eid Jr. (2017), que confirmam a relação contemporânea positiva entre fluxo e retorno e encontram trend-chasing de estrangeiros. Cita também Reis, Meurer e da Silva (2010, Applied Financial Economics), Sanvicente (2014, BAR) e Tabak (2003) — [RBFin – Meurer 2022](https://periodicos.fgv.br/rbfin/article/download/85468/82738/200073)
- Estudo brasileiro sobre compras e vendas por grupo de investidor: os estrangeiros são "the only group that demonstrates positive and significant correlation with past as well as future market returns", e as pessoas físicas mostram efeito disposição. Ano e autores não foram confirmados no snippet — [Revista Economia Aplicada (USP)](https://revistas.usp.br/ee/article/download/140345/157930/382735)
- Gonçalves e Seabra (Revista de Economia, dados mensais 1995–2005): comportamento racional do estrangeiro, entrando após quedas e saindo após altas. O modelo serve à inferência, não à previsão — snippet de busca, artigo em [revistas.usp.br/ee](https://revistas.usp.br/ee/article/download/35973/38690/42358)
- Liderança do Ibovespa Futuro sobre o à vista em alta frequência — [RBFin artigo 3654](https://periodicos.fgv.br/rbfin/article/download/3654/2693/8813) (snippet)
- Volatilidade implícita do Ibovespa ajuda a prever retornos de 20 a 250 dias — [Revista Contabilidade & Finanças, USP](https://periodicos.usp.br/rcf/article/download/186526/172102/493167) (snippet)
- Previsibilidade diária do Ibovespa sob a Hipótese de Mercados Adaptativos — [BCB Trabalho para Discussão 325](https://www.bcb.gov.br/pec/wps/port/TD325.pdf) (snippet)

### Inferences
- A combinação de trend-chasing e relação contemporânea sugere que o fluxo estrangeiro defasado (D+1/D+2) é sobretudo confirmação de tendência, não antecipação. Como filtro de regime, pode reduzir operações contra a tendência dominante, mas o ganho esperado é modesto e precisa de backtest out-of-sample.
- A defasagem de 1 a 2 dias na publicação reduz ainda mais o valor de sinais que, nos estudos, são contemporâneos.

### Gaps
- Não encontrei estudo que use a posição em aberto de estrangeiros em IND/WIN (dados da antiga página "por tipo de participante") para prever retornos.
- Não li os textos completos de Gonçalves Jr. e Eid Jr. (2017), de Sanvicente (2014) nem do estudo da Economia Aplicada; os resultados vêm de citações e snippets.

## 5. Outros filtros diários de contexto usados por traders profissionais de índice no Brasil

### Takeaway
As variáveis macro com evidência acadêmica de relação com o Ibovespa são S&P 500, juros (Selic e expectativas, ou seja, curva DI), câmbio, commodities, risco-país e VIX. As evidências, porém, são mensais ou de efeito temporário. Não encontrei estudo nesta pesquisa sobre gap de abertura, EWZ ou S&P overnight como preditores intradiários do WIN.

### Cited Findings
- Choques de retorno do S&P 500 e de preços de commodities têm efeito positivo e temporário no Ibovespa. A depreciação cambial, a alta de juros, o risco-país e as mudanças de expectativa de juros têm efeito negativo permanente no nível do índice (VAR mensal, 2003–2018) — [RBFin – Meurer 2022](https://periodicos.fgv.br/rbfin/article/download/85468/82738/200073)
- O fluxo estrangeiro em derivativos de dólar (DOL/WDO) é divulgado e acompanhado diariamente. Exemplo: compras líquidas equivalentes a US$ 6,84 bi em um dia, "o maior saldo comprador diário desde pelo menos julho de 2022" — [Eu Quero Investir](https://euqueroinvestir.com/acoes/estrangeiros-bolsa-reeleicao-lula) (snippet); [Mix Vale nov/2026](https://www.mixvale.com.br/2026/11/24/estrangeiros-de-leo-molini-compram-r-375-bi-em-dolar-futuro-na-b3/)
- A posição de estrangeiros em DI futuro também é acompanhada pela imprensa (estoque vendido em taxa passou de 2,886 mi para 3,438 mi de contratos em 2020) — [Suno](https://www.suno.com.br/noticias/investidor-estrangeiro-eleva-posicao-vendida-queda-juros); [IstoÉ Dinheiro](https://istoedinheiro.com.br/estrangeiro-eleva-posicao-vendida-em-taxa-de-juro-futuro-9)

### Inferences
- Filtros práticos implementáveis no MT5, todos dependentes de backtest:
  1. Retorno do ES (S&P 500 futuro) do fechamento local até 9h00.
  2. Variação do WDO e do DI1F (vencimento líquido) na pré-abertura.
  3. Gap de abertura do WIN versus o ajuste anterior.
  4. EWZ no pré-mercado americano.
  5. Calendário macro (Copom, payroll, CPI EUA).
- Em geral, ES, WDO e DI estão disponíveis no próprio MT5 das corretoras brasileiras (WDO e DI pela B3). O ES/EWZ exige fonte externa (não verificado).

### Gaps
- Não encontrei estudo com dados intradiários que teste o S&P overnight, o EWZ ou o gap de abertura como preditores do WIN. Essa pesquisa ficou fora do orçamento de buscas desta tarefa e deve vir de outro pesquisador ou de backtest próprio.
