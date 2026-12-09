"""Teste contra direcao aleatoria.

Pergunta: "a estrategia acerta a DIRECAO melhor que uma moeda, com os mesmos
horarios de entrada e saida?" Mantem os mesmos negocios (mesma variacao de preco
entre entrada e saida) e sorteia o sinal de cada um. Se o resultado real nao for
melhor que ~95% dos sorteios, nao ha evidencia de habilidade direcional.

Complementa o EA com a estrategia "Aleatoria" (que tambem sorteia horarios).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class ResultadoBenchmark:
    resultado_real: float
    media_aleatoria: float
    p95_aleatoria: float
    p_valor: float

    def resumo(self) -> str:
        return (
            f"Resultado real: {self.resultado_real:.2f} | aleatorio medio: {self.media_aleatoria:.2f} | "
            f"aleatorio p95: {self.p95_aleatoria:.2f} | p-valor: {self.p_valor:.4f}"
        )


def benchmark_direcao_aleatoria(direcoes, variacoes_pontos, contratos=1, valor_ponto: float = 0.20,
                                custo_por_negocio: float = 0.0, n_simulacoes: int = 10000,
                                semente: int | None = 0) -> ResultadoBenchmark:
    """direcoes: +1/-1 por negocio. variacoes_pontos: preco_saida - preco_entrada (pontos)."""
    d = np.asarray(direcoes, dtype=float)
    v = np.asarray(variacoes_pontos, dtype=float)
    if d.shape != v.shape or d.size == 0:
        raise ValueError("direcoes e variacoes precisam ter o mesmo tamanho (> 0)")
    c = np.broadcast_to(np.asarray(contratos, dtype=float), v.shape)
    bruto = v * c * valor_ponto
    real = float(np.sum(d * bruto) - custo_por_negocio * d.size)
    rng = np.random.default_rng(semente)
    sinais = rng.choice([-1.0, 1.0], size=(n_simulacoes, d.size))
    sims = (sinais * bruto).sum(axis=1) - custo_por_negocio * d.size
    p = float((np.sum(sims >= real) + 1) / (n_simulacoes + 1))
    return ResultadoBenchmark(real, float(sims.mean()), float(np.percentile(sims, 95)), p)
