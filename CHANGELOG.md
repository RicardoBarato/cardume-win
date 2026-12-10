# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).
Versão do projeto em `CARDUME_VERSAO` (Defs.mqh); o `#property version` dos EAs segue o
formato exigido pelo MT5 (`x.yy`).

## [Não lançado]

### Adicionado
- Comando `gestao`: estudo pré-registrado de stop e alvo medidos pela volatilidade
  (entradas aleatórias contra placebo embaralhado, e entradas da NAV).
- Comando `varrida`: estudo pré-registrado de varrida de stops em 3 níveis.

### Alterado
- O Cardume é só WIN: saiu o suporte ao mini dólar (`--mercado WDO`, `--com-rod-nav`).
- Os EAs gravam em `MQL5\Files\Cardume` da pasta de dados do terminal, não mais em
  `Common\Files`: os arquivos seguem o terminal (inclusive no modo portátil, fora do C:).
  No tester, ficam na pasta do agente. Constante `CARDUME_ARQ_COMUM` em `Defs.mqh`.
- `CardumeDiagFlags` registra no log quando não consegue gravar o CSV.

### Adicionado
- `cardume-validacao lote`: motor comum de estratégias intradiárias (`lote.py`, pacote
  `estrategias/`), só para o WIN.
- `cardume-validacao log-tester`: lista os dias em que o testador não usou ticks reais;
  `cardume-validacao negocios --excluir-dias` tira esses dias da análise.
- Exemplo de configuração para rodar o testador pela linha de comando (`config-tester/`).
- `CMercado::CotacaoValida()`: com bid/ask zerado, book cruzado ou spread acima de
  `CARDUME_SPREAD_MAX_TICKS`, o robô não entra, não move stop e não usa o P/L aberto no
  risco do dia.
- Aviso no log com o resumo do dia quando a perda máxima dispara.
- Script `CardumeExportarTicks`: exporta o histórico de ticks da corretora, um CSV por
  pregão, retomável, rodando pela linha de comando.
- `cardume-validacao fluxo`: estudo de fluxo do tape conforme o pré-registro, com regra
  do tick, exclusão de rolagem, placebo e execução em paralelo por pregão.
- Pesquisa: pré-registro e resultado do estudo de fluxo (nenhuma medida passou).
- `cardume-validacao momentum`: estudo de momentum de fim de dia conforme o
  pré-registro (6 variantes, Holm, DSR, PBO, resultado por ano). Pré-registro, adendo e
  resultado em `docs/pesquisa` (nenhuma variante passou).
- `cardume-validacao noise`: estudo da noise area + VWAP conforme o pré-registro, com
  acerto, payoff, fator de lucro, rebaixamento e resultado por ano (nenhuma variante passou).
- `cardume-validacao acompanhamento`: acompanhamento à frente de ROD_F e NAV desde
  2026-12-11, com regras de parada pré-registradas e custo de execução medido pelo bid/ask
  do coletor (saída de fim de dia no leilão de fechamento).
- `VALIDACAO.md`: a última barra do dia nas séries da corretora inclui o leilão de
  fechamento.

### Corrigido
- P/L aberto calculado pelo bid/ask, e não por `POSITION_PROFIT`: em contrato de bolsa o
  terminal usa o último negócio, e com ticks sintéticos no testador isso dava prejuízo de
  R$ 34 mil numa posição 1 ponto contra, disparando a perda máxima do dia.
- `OptimizationExport.mqh` estava fora do git por uma regra do `.gitignore`; o CI agora
  confere se todo `#include` aponta para arquivo versionado.

### Documentação
- Primeiro resultado do diagnóstico de flags (`docs/DIAGNOSTICO.md`).
- Instalação em outro disco com MT5 portátil (`docs/INSTALACAO.md`).
- Séries contínuas perdem o agressor; histórico disponível na corretora; armadilha dos
  ticks sintéticos no testador (`docs/VALIDACAO.md`).

## [0.1.0] — 2026-12-09 — Fase 0 (fundação)

### Adicionado
- EA `Cardume`: sessão B3 configurável (inclusive zeragem antecipada no vencimento),
  guarda de conta real, kill switch diário recalculado do histórico (perda máxima, meta,
  máximo de entradas, perdas seguidas, parada manual por variável global), stop
  obrigatório, breakeven/trailing, diário de negócios em CSV, exportação diária de cada
  passe de otimização (para PBO/DSR), plugins de estratégia (`Nenhuma`, `Aleatoria`).
- EA `CardumeColetor`: gravação diária de ticks com flags de agressão e book (N níveis).
- EA `CardumeDiagFlags`: diagnóstico das flags de agressão ao vivo e no Strategy Tester.
- Pacote Python `cardume-validacao`: PSR, DSR, MinBTL, PBO/CSCV, Monte Carlo, walk-forward,
  custos do WIN, benchmark de direção aleatória, leitura dos CSVs; 22 testes.
- Documentação, pesquisa de métodos (12/2026), aviso legal, CI.
