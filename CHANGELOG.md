# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).
Versão do projeto em `CARDUME_VERSAO` (Defs.mqh); o `#property version` dos EAs segue o
formato exigido pelo MT5 (`x.yy`).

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
