"""Metricas de desempenho com correcao para testes multiplos.

Referencias:
- Bailey, D. & Lopez de Prado, M. (2012). "The Sharpe Ratio Efficient Frontier".
  Journal of Risk 15(2). (Sharpe probabilistico - PSR)
- Bailey, D. & Lopez de Prado, M. (2014). "The Deflated Sharpe Ratio: Correcting for
  Selection Bias, Backtest Overfitting and Non-Normality". Journal of Portfolio
  Management 40(5). SSRN 2460551. (DSR)
- Bailey, D., Borwein, J., Lopez de Prado, M. & Zhu, Q. (2014). "Pseudo-Mathematics and
  Financial Charlatanism". Notices of the AMS 61(5). SSRN 2308659. (MinBTL)

Convencao: todos os Sharpe aqui sao NAO anualizados, na frequencia da serie
(diaria, se a serie for de resultados diarios), salvo quando indicado.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

EULER_MASCHERONI = 0.5772156649015329


def sharpe(retornos) -> float:
    """Sharpe nao anualizado (media / desvio amostral). 0 se desvio zero."""
    r = np.asarray(retornos, dtype=float)
    if r.size < 2:
        return 0.0
    dp = r.std(ddof=1)
    return 0.0 if dp == 0 else float(r.mean() / dp)


def sharpe_anualizado(retornos, periodos_por_ano: int = 252) -> float:
    return sharpe(retornos) * np.sqrt(periodos_por_ano)


def psr(retornos, sharpe_referencia: float = 0.0) -> float:
    """Sharpe probabilistico: P(Sharpe verdadeiro > referencia).

    Ajusta pelo tamanho da amostra, assimetria e curtose dos retornos:
        PSR = Phi( (SR - SR*) * sqrt(T-1) / sqrt(1 - g3*SR + (g4-1)/4 * SR^2) )
    onde g3 = assimetria e g4 = curtose (nao excedente; normal = 3).
    """
    r = np.asarray(retornos, dtype=float)
    t = r.size
    if t < 3:
        return float("nan")
    sr = sharpe(r)
    g3 = float(stats.skew(r, bias=False))
    g4 = float(stats.kurtosis(r, fisher=False, bias=False))
    denominador = 1.0 - g3 * sr + (g4 - 1.0) / 4.0 * sr**2
    denominador = np.sqrt(max(denominador, 1e-12))
    return float(stats.norm.cdf((sr - sharpe_referencia) * np.sqrt(t - 1) / denominador))


def sharpe_maximo_esperado(n_testes: int, variancia_sharpes: float) -> float:
    """Sharpe maximo esperado entre N variantes SEM habilidade nenhuma.

    E[max SR] ~= sqrt(V[SR]) * ((1-g)*Z^-1(1 - 1/N) + g*Z^-1(1 - 1/(N*e)))
    com g = constante de Euler-Mascheroni. E o "Sharpe de sorte" que uma
    variante precisa superar quando N variantes foram testadas.
    """
    if n_testes <= 1:
        return 0.0
    z1 = stats.norm.ppf(1.0 - 1.0 / n_testes)
    z2 = stats.norm.ppf(1.0 - 1.0 / (n_testes * np.e))
    return float(np.sqrt(variancia_sharpes) * ((1 - EULER_MASCHERONI) * z1 + EULER_MASCHERONI * z2))


def dsr(retornos, n_testes: int, variancia_sharpes: float) -> float:
    """Sharpe deflacionado: PSR usando como referencia o Sharpe maximo esperado por sorte.

    retornos          serie da variante escolhida (a melhor)
    n_testes          numero de variantes efetivamente testadas (TODAS, inclusive descartadas)
    variancia_sharpes variancia dos Sharpe (nao anualizados) entre as variantes testadas

    Interpretacao: DSR > 0.95 -> evidencia de habilidade apos descontar a selecao.
    """
    return psr(retornos, sharpe_maximo_esperado(n_testes, variancia_sharpes))


def dsr_de_matriz(matriz) -> dict:
    """DSR da melhor coluna de uma matriz T x N (linhas = periodos, colunas = variantes)."""
    m = np.asarray(matriz, dtype=float)
    sharpes = np.array([sharpe(m[:, j]) for j in range(m.shape[1])])
    melhor = int(np.argmax(sharpes))
    var = float(np.var(sharpes, ddof=1)) if sharpes.size > 1 else 0.0
    return {
        "melhor_coluna": melhor,
        "sharpe_melhor": float(sharpes[melhor]),
        "n_testes": int(m.shape[1]),
        "variancia_sharpes": var,
        "sharpe_sorte": sharpe_maximo_esperado(m.shape[1], var),
        "psr": psr(m[:, melhor]),
        "dsr": dsr(m[:, melhor], m.shape[1], var),
    }


def min_btl_anos(n_testes: int, sharpe_anual_alvo: float = 1.0) -> float:
    """Comprimento minimo de backtest (anos) para que, testando N variantes sem
    habilidade, o Sharpe anual maximo esperado NAO passe de sharpe_anual_alvo.

    MinBTL ~= ((1-g)*Z^-1(1-1/N) + g*Z^-1(1-1/(N*e)))^2 / SR_alvo^2
    """
    if n_testes <= 1:
        return 0.0
    z1 = stats.norm.ppf(1.0 - 1.0 / n_testes)
    z2 = stats.norm.ppf(1.0 - 1.0 / (n_testes * np.e))
    return float(((1 - EULER_MASCHERONI) * z1 + EULER_MASCHERONI * z2) ** 2 / sharpe_anual_alvo**2)
