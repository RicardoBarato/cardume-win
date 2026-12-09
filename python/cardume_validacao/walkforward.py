"""Janelas de walk-forward.

Rolante:  [treino][teste] anda para frente com o mesmo tamanho de treino.
Ancorada: o treino sempre comeca no inicio e cresce.

O resultado de interesse e a CONCATENACAO dos trechos de teste: e o mais perto
de "como teria sido operar re-otimizando periodicamente".

Para dados de mercado, deixe um "embargo" entre treino e teste quando os
rotulos/sinais usam janelas que atravessam a fronteira (Lopez de Prado, 2018).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Janela:
    treino_inicio: int
    treino_fim: int   # exclusivo
    teste_inicio: int
    teste_fim: int    # exclusivo

    def indices_treino(self) -> np.ndarray:
        return np.arange(self.treino_inicio, self.treino_fim)

    def indices_teste(self) -> np.ndarray:
        return np.arange(self.teste_inicio, self.teste_fim)


def janelas_walk_forward(n_periodos: int, tam_treino: int, tam_teste: int,
                         ancorada: bool = False, embargo: int = 0) -> list[Janela]:
    """Gera janelas sobre indices 0..n_periodos-1 (ex.: dias de pregao)."""
    if min(tam_treino, tam_teste) <= 0:
        raise ValueError("tamanhos de treino e teste precisam ser positivos")
    if embargo < 0:
        raise ValueError("embargo nao pode ser negativo")
    janelas = []
    inicio_teste = tam_treino + embargo
    while inicio_teste + tam_teste <= n_periodos:
        fim_treino = inicio_teste - embargo
        ini_treino = 0 if ancorada else fim_treino - tam_treino
        janelas.append(Janela(ini_treino, fim_treino, inicio_teste, inicio_teste + tam_teste))
        inicio_teste += tam_teste
    return janelas


def eficiencia_walk_forward(resultado_teste_anualizado: float, resultado_treino_anualizado: float) -> float:
    """WFE = desempenho no teste / desempenho no treino (mesma unidade, anualizada).
    Regra pratica comum: WFE < 0.5 sugere otimizacao excessiva."""
    if resultado_treino_anualizado == 0:
        return float("nan")
    return resultado_teste_anualizado / resultado_treino_anualizado
