"""Modelo de custos do mini indice (WIN) na B3.

Valores padrao (pesquisa de 12/2026, ver docs/CONTRATO-WIN.md):
- 1 ponto = R$ 0,20 por contrato; tick minimo = 5 pontos (R$ 1,00)
- Taxas B3 (emolumentos + registro), day trade, faixa de menor volume de
  pessoa fisica: ~R$ 0,25 por contrato por lado (tabela B3 v4.1, 2025).
  CONFIRA a tabela vigente: os valores mudam por faixa de volume.
- Corretagem: 0 por padrao (muitas corretoras zeram no mini). Ajuste a sua.
- Escorregamento (slippage): 1 tick por lado em ordens a mercado/stop em dia
  normal; use 2-3 ticks em dias de noticia. O Strategy Tester do MT5 NAO
  simula slippage.

Nao conte em dobro: se o testador ja descontou comissao, zere taxa/corretagem aqui.
Impostos (IR day trade) nao entram aqui: sao sobre o lucro liquido mensal.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ModeloCustosWIN:
    valor_ponto: float = 0.20
    tick_pontos: float = 5.0
    taxa_b3_por_lado: float = 0.25
    corretagem_por_lado: float = 0.0
    slippage_ticks_por_lado: float = 1.0

    def custo_por_contrato_ida_volta(self) -> float:
        """R$ por contrato para entrar e sair."""
        taxas = 2 * (self.taxa_b3_por_lado + self.corretagem_por_lado)
        slip = 2 * self.slippage_ticks_por_lado * self.tick_pontos * self.valor_ponto
        return taxas + slip

    def custo_em_pontos(self) -> float:
        """Custo de ida e volta expresso em pontos do indice (por contrato)."""
        return self.custo_por_contrato_ida_volta() / self.valor_ponto

    def aplicar(self, resultados_brutos, contratos=1):
        """Desconta o custo de ida e volta de cada negocio (R$)."""
        r = np.asarray(resultados_brutos, dtype=float)
        c = np.broadcast_to(np.asarray(contratos, dtype=float), r.shape)
        return r - c * self.custo_por_contrato_ida_volta()

    def pontos_para_reais(self, pontos, contratos=1):
        return np.asarray(pontos, dtype=float) * self.valor_ponto * np.asarray(contratos, dtype=float)
