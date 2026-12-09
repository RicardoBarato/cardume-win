# 🐟 Cardume

**Robô open source para o mini índice (WIN) da B3 no MetaTrader 5.**
Lê o fluxo, segue o rastro dos grandes players e, antes de tudo, se recusa a perder o que não pode.

![Licença](https://img.shields.io/badge/licen%C3%A7a-GPL--3.0-blue)
![Fase](https://img.shields.io/badge/fase-0%20%E2%80%94%20funda%C3%A7%C3%A3o-orange)

> ⚠️ **Software experimental, sem garantia.** Não é recomendação de investimento.
> Futuros podem gerar perdas maiores que o capital depositado. Leia o [AVISO-LEGAL](AVISO-LEGAL.md).

---

## Por que "Cardume"

Peixe pequeno sobrevive nadando junto e prestando atenção no movimento dos grandes.
O projeto é isso: uma **comunidade** construindo, em código aberto, um robô que lê o
fluxo do WIN — e que trata **validação e gestão de risco como a parte principal**,
não como detalhe.

## O que a pesquisa mostrou (e por que o projeto é desenhado assim)

O ponto de partida foi uma pesquisa com fontes acadêmicas e práticas
([relatório completo](docs/pesquisa/2026-12-metodos-winfut-mt5.md)). Os pontos que guiam o projeto:

- **Nenhuma estratégia intraday forte tem teste publicado no WIN.** A evidência mais
  sólida (momentum de fim de dia, Baltussen et al. 2021) vem de ES/NQ/DAX. No WIN é
  hipótese, a ser testada com rigor.
- **Validação e custos decidem mais que a escolha do sinal.** O rompimento da faixa
  de abertura tem ganho bruto real, mas some depois dos custos.
- **Fluxo de ordens tem ciência em segundos, folclore em minutos.** Serve como filtro
  e para decidir a execução, não como motor de entrada.
- **O MT5 entrega o lado agressor na B3, mas não o histórico do book nem a corretora.**
  Por isso o Cardume grava o próprio acervo de ticks e book desde o primeiro dia.

## O que já existe (Fase 0 — fundação)

| Componente | O que faz |
|---|---|
| [`Cardume.mq5`](mql5/MQL5/Experts/Cardume/Cardume.mq5) | EA núcleo: horários da B3, guarda de conta real, kill switch diário, stop obrigatório, zeragem (inclusive no vencimento), diário de negócios, exportação de otimização. Estratégias entram como plugins. |
| [`CardumeColetor.mq5`](mql5/MQL5/Experts/Cardume/CardumeColetor.mq5) | Grava ticks (com flags de agressão) e book em CSV, todo dia. Não opera. |
| [`CardumeDiagFlags.mq5`](mql5/MQL5/Experts/Cardume/CardumeDiagFlags.mq5) | Mede se o feed da sua corretora entrega o agressor e se o Strategy Tester preserva isso. Não opera. |
| [`python/`](python/) | Validação estatística: Sharpe deflacionado, probabilidade de overfitting (PBO/CSCV), Monte Carlo, walk-forward, custos do WIN, benchmark aleatório. |

**Padrões seguros:** a estratégia padrão é `Nenhuma` (não envia ordens), conta real é
bloqueada até você liberar explicitamente, e o EA não inicia sem stop nem sem perda
máxima diária.

## Começando

1. Instale o MT5 da sua corretora e abra uma **conta demo**.
2. Siga o [guia de instalação](docs/INSTALACAO.md) (script `scripts/instalar.ps1`).
3. Rode o [diagnóstico de flags](docs/DIAGNOSTICO.md) e ligue o [coletor](docs/COLETOR.md).
4. Leia o [protocolo de validação](docs/VALIDACAO.md) antes de confiar em qualquer backtest.

## Roadmap

| Fase | Conteúdo | Status |
|---|---|---|
| 0 | Núcleo de segurança, coletor, diagnóstico, validação em Python | **em andamento** |
| 1 | Momentum de fim de dia; noise area + VWAP | planejada |
| 2 | Fluxo do tape (delta/CVD, footprint, lotes grandes) como filtro | planejada |
| 3 | Book (OBI, OFI, microprice) — após 6+ meses gravados | planejada |
| 4 | Meta-labeling / ML com exportação ONNX | planejada |

Detalhes em [docs/ROADMAP.md](docs/ROADMAP.md) e arquitetura em [docs/ARQUITETURA.md](docs/ARQUITETURA.md).

## Contribuindo

Toda contribuição é bem-vinda — código, testes, documentação, dados de diagnóstico do
seu feed. Leia o [CONTRIBUTING](CONTRIBUTING.md). Regra de ouro: **nenhuma estratégia
entra sem passar pelo protocolo de validação**, e **nunca** publique dados da sua conta.

## Licença

[GPL-3.0](LICENSE). Você pode usar, estudar, modificar e redistribuir. Quem
distribuir versões modificadas precisa manter o código aberto sob a mesma licença —
ninguém pode fechar o Cardume e vendê-lo como caixa-preta.
