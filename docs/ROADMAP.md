# Roadmap

Baseado no [relatório de pesquisa de 12/2026](pesquisa/2026-12-metodos-winfut-mt5.md).
Cada fase só avança quando a anterior estiver validada.

## Fase 0 — Fundação *(em andamento)*

- [x] Núcleo MQL5: sessão B3, guarda de conta real, kill switch, stop obrigatório, zeragem no vencimento
- [x] Plugins de estratégia (`Nenhuma`, `Aleatoria` como benchmark)
- [x] Diário de negócios e exportação diária de cada passe de otimização
- [x] Coletor de ticks e book
- [x] Diagnóstico de flags de agressão
- [x] Validação em Python: DSR, PBO/CSCV, Monte Carlo, walk-forward, custos, benchmark
- [x] **Experimento das flags** (2026-12-09): feed entrega o agressor em ~98,4% dos negócios; tester preserva as flags, com ~3% menos negócios ([resultado](DIAGNOSTICO.md#resultados-medidos))
- [ ] Explicar a diferença de ~3% entre tester e ao vivo antes de calibrar limiares absolutos de delta
- [x] Conta em modo **hedge**: executor testado no tester com a `Aleatoria` (2026-12-09). Para operar, preferir netting
- [ ] Medir quantos níveis de book a corretora entrega
- [ ] Ligar o coletor diariamente em conta demo
- [x] Teste de infraestrutura no tester (2026-12-09): `Aleatoria` no WINZ26, 16/10–08/12. Stop, alvo, zeragem, limite de entradas, perdas seguidas e diário conferidos; achou e corrigiu o P/L aberto com cotação ruim. *Correção:* a corretora só tinha ticks reais a partir de 03/12, então o período antes disso rodou com ticks gerados das barras de 1 min (suficiente para testar a mecânica, não para medir resultado)
- [ ] Teste de infraestrutura em conta demo
- [x] Medir histórico disponível: `WIN$N`/`WIN@N` com barras de 1 min desde 2021-12-09; contratos vencidos não disponíveis ([detalhes](VALIDACAO.md#o-que-a-clear-entrega-medido-em-2026-12-09))
- [ ] Confirmar em fonte primária: grade horária vigente, tabela de tarifas B3, margem, corretagem

## Fase 1 — Primeira estratégia (baixa frequência)

- [x] **Momentum de fim de dia** (r_ROD, Baltussen et al. 2021), 6 variantes pré-registradas na `WIN@N` 2021–2026: **nenhuma passou**; ROD na janela do futuro chegou perto (+16 pts líquidos/op, positivo nos 5 anos, mas caindo para ~+2 em 2025–2026; Holm 0,086, DSR 0,81) ([resultado](pesquisa/2026-12-resultado-momentum.md))
- [x] **Lote de 12 estratégias** (rompimentos da abertura, de NY e do dia anterior, gaps, VWAP, RSI2, 9.1, NAV sem almoço), triagem no WIN e confirmação no WDO: **nenhuma sobreviveu**. ROMPE_ANT e NAV_SEM_ALMOCO passaram na triagem, mas o bruto no WDO foi ~0; ROD_F e NAV também não se repetiram no WDO ([resultado](pesquisa/2026-12-resultado-lote.md))
- [ ] **Acompanhamento à frente de ROD_F e NAV** desde 2026-12-11 ([pré-registro](pesquisa/2026-12-preregistro-acompanhamento.md)); marcos de parada em 60, 120 e 250 pregões; `cardume-validacao acompanhamento --baixar ...`
- [ ] Plugins ROD_F e NAV no EA, com saída de fim de dia no leilão de fechamento, reproduzindo no testador as operações do Python
- [x] **Noise area + VWAP** (Zarattini, Aziz & Barbon), 2 variantes pré-registradas: **nenhuma passou**; a do artigo (stop no VWAP) chegou perto: +37 pts líquidos/op, acerto 36%, payoff 2,1, 4 de 5 anos positivos, Holm 0,068, DSR 0,65 ([resultado](pesquisa/2026-12-resultado-noise-area.md))
- [ ] Regra pré-registrada, teste em `WIN@N` (OHLC 1 min, ~5 anos) e conferência no contrato vigente com ticks reais, DSR contando todas as variantes, PBO
- [ ] Filtros de regime testados como variáveis: range da 1ª hora vs ATR, dias de payroll/CPI/Copom, WDO
- [ ] Incubação de 1–3 meses em demo ou com 1 contrato

## Fase 2 — Fluxo do tape como filtro

*Começa quando o diagnóstico confirmar que as flags sobrevivem no tester.*

- [x] Estudo pré-registrado de delta/CVD/lotes grandes na WIN@N 2026 com lado inferido pela regra do tick: **nenhuma medida passou** ([resultado](pesquisa/2026-12-resultado-fluxo.md))
- [ ] Novo pré-registro com o agressor real gravado pelo coletor (desde 2026-12-03), com as lições do primeiro estudo
- [ ] Delta/CVD com regras explícitas (só negócios; flag 0 à parte; 96 indefinido; leilões fora; CVD zerado por sessão)
- [ ] Footprint, absorção, sweeps, lotes grandes
- [ ] Cada filtro entra só se melhorar o DSR da Fase 1 fora da amostra
- [ ] Filtro diário de posição de estrangeiros (Boletim Diário do Mercado da B3, D+1/D+2)

## Fase 3 — Book *(após 6+ meses de dados gravados)*

- [ ] OBI, OFI multinível, microprice como filtro e como lógica de execução (passiva vs agressiva)
- [ ] Replay por símbolo customizado ou conversão para hftbacktest (fila e latência)
- [ ] Pesquisa: detecção de iceberg

## Fase 4 — Machine learning

- [ ] Meta-labeling com triple barrier sobre os sinais das fases anteriores
- [ ] Purged/embargoed CV; exportação ONNX executada no EA

## Fora do roadmap (por falta de evidência ou de dados)

Saldo por corretora (não disponível no MT5), VPIN como sinal direcional, ORB puro de
5 minutos, gap fade simples, arbitragem de lead-lag.
