# cardume-validacao

Ferramentas em Python para **derrubar estratégias ruins antes que elas cheguem ao dinheiro**.

Ficam fora do caminho das ordens: o robô roda inteiro no MT5 (MQL5). Aqui só se lê o
que o MT5 gravou e se calcula se o resultado é real ou sorte.

| Módulo | O que faz |
|---|---|
| `metricas` | Sharpe, Sharpe probabilístico (PSR), **Sharpe deflacionado (DSR)**, comprimento mínimo de backtest (MinBTL) |
| `pbo` | **Probabilidade de overfitting** (PBO) via CSCV |
| `montecarlo` | Bootstrap dos negócios: distribuição de resultado final e de rebaixamento |
| `walkforward` | Janelas de treino/teste (rolante ou ancorada, com embargo) |
| `custos` | Modelo de custos do WIN (taxas B3, corretagem, slippage) |
| `benchmark` | Teste contra direção aleatória |
| `io_mt5` | Leitura dos CSVs gravados pelos EAs do Cardume |

## Instalação

```powershell
cd python
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## Uso

```powershell
# Depois de uma otimizacao no Strategy Tester com o EA Cardume:
cardume-validacao otimizacao --diario "<Dados>\MQL5\Files\Cardume\otimizacao_WINZ26_..._diario.csv" --passes "<...>_passes.csv"

# Diario de negocios de um teste unico ou de conta demo:
cardume-validacao negocios --arquivo "<Agente>\MQL5\Files\Cardume\negocios_WINZ26_26120900_tester.csv" --limite-rebaixamento 600

cardume-validacao custos --slippage 2
cardume-validacao minbtl --testes 200 --sharpe-alvo 1.0
```

`<Dados>` é a pasta de dados do terminal (*Arquivo → Abrir pasta de dados*); `<Agente>` é
`<Dados>\Tester\Agent-*` (ou `%APPDATA%\MetaQuotes\Tester\...` fora do modo portátil). O protocolo completo de
validação está em [`docs/VALIDACAO.md`](../docs/VALIDACAO.md).
