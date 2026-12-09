"""Cardume - validacao estatistica de estrategias.

Modulos:
    metricas     Sharpe, Sharpe probabilistico (PSR), Sharpe deflacionado (DSR), MinBTL
    pbo          Probabilidade de overfitting via CSCV (Bailey, Borwein, Lopez de Prado, Zhu)
    montecarlo   Bootstrap de negocios: distribuicao de resultado e rebaixamento
    walkforward  Janelas de treino/teste (rolante ou ancorada)
    custos       Modelo de custos do WIN na B3
    benchmark    Teste contra direcao aleatoria
    io_mt5       Leitura dos CSVs gravados pelos EAs do Cardume

Licenca: GPL-3.0-or-later.
"""

__version__ = "0.1.0"
