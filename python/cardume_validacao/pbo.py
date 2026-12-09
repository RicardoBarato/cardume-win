"""Probabilidade de overfitting do backtest (PBO) via CSCV.

Referencia: Bailey, D., Borwein, J., Lopez de Prado, M. & Zhu, Q. (2017).
"The Probability of Backtest Overfitting". Journal of Computational Finance 20(4).
SSRN 2326253.

Ideia (Combinatorially Symmetric Cross-Validation):
1. Matriz M (T periodos x N variantes) com o resultado de TODAS as variantes testadas.
2. Divide as linhas em S blocos contiguos (S par).
3. Para cada combinacao de S/2 blocos como "dentro da amostra" (IS), o resto e "fora" (OOS).
4. Escolhe a melhor variante no IS (maior Sharpe) e ve em que posicao relativa
   ela fica no OOS: w = rank / (N + 1); logit = ln(w / (1 - w)).
5. PBO = fracao das combinacoes em que a melhor do IS ficou abaixo da mediana no OOS
   (logit <= 0).

Leitura: PBO perto de 0 = a selecao generaliza; PBO >= 0.5 = selecionar a melhor
variante nao ajuda (ou atrapalha) fora da amostra -> overfitting.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations
from math import comb

import numpy as np
from scipy import stats


@dataclass
class ResultadoPBO:
    pbo: float
    n_combinacoes: int
    n_variantes: int
    n_blocos: int
    logits: np.ndarray = field(repr=False)
    sharpe_is_melhor: np.ndarray = field(repr=False)
    sharpe_oos_melhor: np.ndarray = field(repr=False)
    prob_perda_oos: float = 0.0
    inclinacao_degradacao: float = 0.0

    def resumo(self) -> str:
        return (
            f"PBO = {self.pbo:.3f} ({self.n_combinacoes} combinacoes, {self.n_variantes} variantes, "
            f"{self.n_blocos} blocos)\n"
            f"Prob. da melhor variante do IS ter Sharpe < 0 no OOS = {self.prob_perda_oos:.3f}\n"
            f"Degradacao (inclinacao Sharpe OOS ~ Sharpe IS) = {self.inclinacao_degradacao:.3f}"
        )


def _sharpe_por_coluna(soma, soma_q, n):
    media = soma / n
    var = (soma_q - n * media**2) / max(n - 1, 1)
    dp = np.sqrt(np.maximum(var, 0.0))
    with np.errstate(divide="ignore", invalid="ignore"):
        sr = np.where(dp > 0, media / dp, 0.0)
    return sr


def pbo_cscv(matriz, n_blocos: int = 16, max_combinacoes: int | None = 20000, semente: int = 0) -> ResultadoPBO:
    """Calcula o PBO. matriz: T x N (linhas = dias, colunas = variantes).

    n_blocos      S (par). 16 e o valor do artigo; use menos se T for curto
                  (cada bloco deveria ter pelo menos ~20 dias).
    max_combinacoes  se C(S, S/2) for maior, sorteia esse numero de combinacoes.
    """
    m = np.asarray(matriz, dtype=float)
    if m.ndim != 2 or m.shape[1] < 2:
        raise ValueError("matriz precisa ser T x N com N >= 2 variantes")
    if n_blocos % 2 != 0 or n_blocos < 2:
        raise ValueError("n_blocos precisa ser par e >= 2")
    t, n = m.shape
    if t < n_blocos * 2:
        raise ValueError(f"poucos periodos ({t}) para {n_blocos} blocos")

    blocos = np.array_split(np.arange(t), n_blocos)
    soma = np.stack([m[b].sum(axis=0) for b in blocos])          # S x N
    soma_q = np.stack([(m[b] ** 2).sum(axis=0) for b in blocos])  # S x N
    tam = np.array([len(b) for b in blocos])

    metade = n_blocos // 2
    total = comb(n_blocos, metade)
    todas = range(n_blocos)
    if max_combinacoes is not None and total > max_combinacoes:
        rng = np.random.default_rng(semente)
        escolhidas = {tuple(sorted(rng.choice(n_blocos, metade, replace=False))) for _ in range(max_combinacoes * 2)}
        combos = list(escolhidas)[:max_combinacoes]
    else:
        combos = list(combinations(todas, metade))

    logits, sr_is_best, sr_oos_best = [], [], []
    for c in combos:
        mask = np.zeros(n_blocos, dtype=bool)
        mask[list(c)] = True
        sr_is = _sharpe_por_coluna(soma[mask].sum(0), soma_q[mask].sum(0), tam[mask].sum())
        sr_oos = _sharpe_por_coluna(soma[~mask].sum(0), soma_q[~mask].sum(0), tam[~mask].sum())
        melhor = int(np.argmax(sr_is))
        rank = stats.rankdata(sr_oos)[melhor]       # 1 = pior, N = melhor
        w = rank / (n + 1.0)
        logits.append(np.log(w / (1.0 - w)))
        sr_is_best.append(sr_is[melhor])
        sr_oos_best.append(sr_oos[melhor])

    logits = np.array(logits)
    sr_is_best = np.array(sr_is_best)
    sr_oos_best = np.array(sr_oos_best)
    inclinacao = float(np.polyfit(sr_is_best, sr_oos_best, 1)[0]) if np.ptp(sr_is_best) > 0 else 0.0
    return ResultadoPBO(
        pbo=float(np.mean(logits <= 0)),
        n_combinacoes=len(combos),
        n_variantes=n,
        n_blocos=n_blocos,
        logits=logits,
        sharpe_is_melhor=sr_is_best,
        sharpe_oos_melhor=sr_oos_best,
        prob_perda_oos=float(np.mean(sr_oos_best < 0)),
        inclinacao_degradacao=inclinacao,
    )
