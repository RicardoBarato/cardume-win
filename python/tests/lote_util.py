"""Pregao sintetico para testar estrategias do lote sem dados reais."""

import numpy as np
import pandas as pd

from cardume_validacao.lote import WIN, Dia


def fazer_dia(precos, inicio="09:00", dia="2026-03-10", t_fim="18:25", fech_ant=None, max_ant=None,
              min_ant=None, amp20=2000.0, spread=0.0, volume=100.0):
    """precos: um fechamento por minuto a partir de `inicio`. Abertura = fechamento anterior;
    maxima/minima = max/min(abertura, fechamento) +/- spread. A ultima barra faz o papel do leilao."""
    precos = np.asarray(precos, float)
    d = pd.Timestamp(dia)
    t = d + pd.Timedelta(hours=int(inicio[:2]), minutes=int(inicio[3:])) + pd.to_timedelta(np.arange(len(precos)), unit="min")
    aber = np.r_[precos[0], precos[:-1]]
    barras = pd.DataFrame({"t": t, "open": aber, "high": np.maximum(aber, precos) + spread,
                           "low": np.minimum(aber, precos) - spread, "close": precos, "volume": volume})
    fim = d + pd.Timedelta(hours=int(t_fim[:2]), minutes=int(t_fim[3:]))
    barras = barras[barras["t"] < fim].reset_index(drop=True)
    p0 = precos[0]
    return Dia(d, fim, barras, p0 if fech_ant is None else fech_ant, p0 + 500 if max_ant is None else max_ant,
               p0 - 500 if min_ant is None else min_ant, amp20, WIN)


def minutos(hhmm_ini, hhmm_fim="18:25"):
    """Quantidade de minutos entre dois horarios."""
    a = int(hhmm_ini[:2]) * 60 + int(hhmm_ini[3:])
    b = int(hhmm_fim[:2]) * 60 + int(hhmm_fim[3:])
    return b - a
