"""Monte Carlo por reamostragem de negocios (bootstrap).

Pergunta que responde: "se a sequencia dos meus negocios tivesse sido outra,
qual o pior rebaixamento razoavel e qual a chance de terminar no prejuizo?"

Limitacao: assume negocios independentes. Se houver dependencia (sequencias de
perdas em certos regimes), use bootstrap em blocos (tamanho_bloco > 1).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def rebaixamento_maximo(curva) -> float:
    """Maior queda (em R$) da curva de resultado acumulado a partir de um pico."""
    c = np.concatenate([[0.0], np.asarray(curva, dtype=float)])
    return float(np.max(np.maximum.accumulate(c) - c))


@dataclass
class ResultadoMonteCarlo:
    n_simulacoes: int
    resultado_final_p05: float
    resultado_final_p50: float
    resultado_final_p95: float
    rebaixamento_p50: float
    rebaixamento_p95: float
    rebaixamento_p99: float
    prob_prejuizo: float
    prob_rebaixamento_acima_limite: float | None

    def resumo(self) -> str:
        linhas = [
            f"Simulacoes: {self.n_simulacoes}",
            f"Resultado final (R$)  p5={self.resultado_final_p05:.2f}  p50={self.resultado_final_p50:.2f}  p95={self.resultado_final_p95:.2f}",
            f"Rebaixamento max (R$) p50={self.rebaixamento_p50:.2f}  p95={self.rebaixamento_p95:.2f}  p99={self.rebaixamento_p99:.2f}",
            f"Probabilidade de terminar no prejuizo: {self.prob_prejuizo:.3f}",
        ]
        if self.prob_rebaixamento_acima_limite is not None:
            linhas.append(f"Probabilidade de rebaixamento acima do limite: {self.prob_rebaixamento_acima_limite:.3f}")
        return "\n".join(linhas)


def bootstrap_negocios(
    resultados,
    n_simulacoes: int = 10000,
    n_negocios: int | None = None,
    tamanho_bloco: int = 1,
    limite_rebaixamento: float | None = None,
    semente: int | None = 0,
) -> ResultadoMonteCarlo:
    """Reamostra os resultados (R$) por negocio com reposicao.

    n_negocios           tamanho de cada simulacao (padrao: o mesmo da amostra)
    tamanho_bloco        >1 reamostra blocos contiguos (preserva dependencia curta)
    limite_rebaixamento  se informado, calcula P(rebaixamento > limite)
    """
    x = np.asarray(resultados, dtype=float)
    if x.size == 0:
        raise ValueError("lista de resultados vazia")
    rng = np.random.default_rng(semente)
    k = n_negocios or x.size
    if tamanho_bloco <= 1:
        amostras = rng.choice(x, size=(n_simulacoes, k), replace=True)
    else:
        n_blocos = int(np.ceil(k / tamanho_bloco))
        inicios = rng.integers(0, max(x.size - tamanho_bloco + 1, 1), size=(n_simulacoes, n_blocos))
        idx = (inicios[:, :, None] + np.arange(tamanho_bloco)[None, None, :]).reshape(n_simulacoes, -1)[:, :k]
        amostras = x[np.minimum(idx, x.size - 1)]
    curvas = np.cumsum(amostras, axis=1)
    curvas0 = np.concatenate([np.zeros((n_simulacoes, 1)), curvas], axis=1)
    rebaix = np.max(np.maximum.accumulate(curvas0, axis=1) - curvas0, axis=1)
    finais = curvas[:, -1]
    return ResultadoMonteCarlo(
        n_simulacoes=n_simulacoes,
        resultado_final_p05=float(np.percentile(finais, 5)),
        resultado_final_p50=float(np.percentile(finais, 50)),
        resultado_final_p95=float(np.percentile(finais, 95)),
        rebaixamento_p50=float(np.percentile(rebaix, 50)),
        rebaixamento_p95=float(np.percentile(rebaix, 95)),
        rebaixamento_p99=float(np.percentile(rebaix, 99)),
        prob_prejuizo=float(np.mean(finais < 0)),
        prob_rebaixamento_acima_limite=None if limite_rebaixamento is None else float(np.mean(rebaix > limite_rebaixamento)),
    )
