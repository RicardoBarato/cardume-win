# Arquitetura

## Princípio

**Tudo que toca em ordem roda dentro do MT5, em MQL5.** Python fica fora do caminho das
ordens: pesquisa, validação, treino de modelos e monitoramento. Assim o robô funciona
mesmo que o Python caia, e o mesmo código roda no Strategy Tester com ticks reais.

```mermaid
flowchart LR
    subgraph MT5["MetaTrader 5 (MQL5)"]
        direction TB
        EA["Cardume.mq5<br/>núcleo"]
        COL["CardumeColetor.mq5<br/>ticks + book"]
        DIAG["CardumeDiagFlags.mq5<br/>diagnóstico"]
    end
    subgraph Arquivos["MQL5\\Files\\Cardume"]
        NEG["negocios_*.csv"]
        OTI["otimizacao_*.csv"]
        DAD["dados/SIMB/ticks_*.csv<br/>book_*.csv"]
        DF["diag_flags_*.csv"]
    end
    subgraph PY["Python (fora do loop)"]
        VAL["cardume_validacao<br/>DSR · PBO · Monte Carlo · custos"]
    end
    EA --> NEG
    EA --> OTI
    COL --> DAD
    DIAG --> DF
    NEG --> VAL
    OTI --> VAL
    DAD --> VAL
```

## O núcleo (`Cardume.mq5`)

O ciclo roda a cada tick e a cada segundo (timer). A **ordem dos passos é a ordem de
prioridade** — segurança sempre antes de estratégia:

1. **Parada manual** — variável global `CARDUME_PARAR ≠ 0` → zera e para.
2. **Horário de zeragem** — zeragem normal ou antecipada no dia de vencimento.
3. **Limites do dia** — perda máxima (fechado + aberto) ou meta → zera e bloqueia.
4. **Proteção da posição** — breakeven e trailing (opcionais).
5. **Estratégia** — só em barra nova; a estratégia devolve a direção desejada.
6. **Filtros de entrada** — janela de entradas, limites de risco, teto de contratos.

```
Include/Cardume/
├── Core/        Defs (constantes/enums), Logger, TimeUtils
├── Market/      CMercado: tick, ponto, volume, vencimento, netting
├── Session/     CSessao: janela de entradas, zeragem, dias bloqueados
├── Risk/        CGestorRisco: kill switch recalculado do histórico
├── Execution/   CExecutor: ordens com stop obrigatório, zeragem, stops móveis
├── Journal/     CDiario: CSV de cada negócio
├── Tester/      exportação diária por passe de otimização (frames)
├── Flow/        classificação do agressor (base do order flow)
└── Strategies/  CEstrategia (interface) + plugins
```

### Decisões de projeto

| Decisão | Motivo |
|---|---|
| Estado de risco recalculado do histórico de negócios | Sobrevive a reinício, queda de conexão ou troca de gráfico. Se a perda máxima foi atingida, continua bloqueado. |
| Estratégia não envia ordens | Toda estratégia herda horário, kill switch, stop e diário. Evita que um plugin "esqueça" a segurança. |
| Sinal só em barra nova e com barras fechadas | Evita olhar o futuro (*look-ahead*) e torna o backtest reprodutível. |
| Conta real bloqueada por padrão | Ninguém opera dinheiro real por acidente. |
| Netting e magic number | A B3 é netting: uma posição por símbolo. O robô identifica a sua pelo magic. |
| Horários sempre em parâmetros | A B3 muda a grade (ex.: horário de verão dos EUA). |
| Série contínua (`WIN$`) bloqueada ao vivo | Não é negociável; serve só para estudo. |
| Arquivos em `MQL5\Files` do terminal | Seguem a pasta de dados (inclusive no modo portátil, fora do C:). No tester ficam na pasta do agente. Para usar a pasta `Common`, troque `CARDUME_ARQ_COMUM` em `Defs.mqh`. |
| Código MQL5 em ASCII | O MetaEditor não trata bem UTF-8 sem BOM. |

## Fases seguintes

- **Fluxo (Fase 2):** módulos em `Flow/` alimentados por `CopyTicks` (não `SymbolInfoTick`,
  que não traz as flags), entregando delta/CVD/footprint às estratégias via `AoTick`.
- **Book (Fase 3):** `OnBookEvent` + replay do acervo gravado pelo coletor.
- **ML (Fase 4):** modelos treinados em Python e exportados em ONNX, executados dentro do EA.
