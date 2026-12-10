"""E5-E7 e E9: gaps de abertura e afastamento da VWAP (ver o pre-registro do lote)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ..lote import UM_MIN, Dia, estrategia

FILTRO_GAP = 0.15       # |gap| minimo, em A
STOP_GAP = 0.15         # E5 e E6
STOP_FECHADO = 0.20     # E7
DESVIO_VWAP = 0.35      # E9
STOP_VWAP = 0.15        # E9


def _gap(d: Dia) -> float | None:
    """Gap = abertura - fechamento anterior; None se |gap| < 0,15 A."""
    gap = d.abertura - d.fech_ant
    if not np.isfinite(gap) or abs(gap) < FILTRO_GAP * d.amp20:
        return None
    return gap


def _a_mercado_0905(d: Dia, direcao: int, stop_a: float, alvo: float | None = None,
                    limite: pd.Timestamp | None = None) -> list[dict]:
    h = d.h("09:05")
    ent = d.preco(h)
    if not np.isfinite(ent):
        return []
    stop = ent - direcao * stop_a * d.amp20
    saida = d.sair(direcao, h, ent, stop=stop, alvo=alvo, limite=limite)
    return [d.operacao(direcao, h, ent, saida)]


@estrategia("GAP_FADE")
def gap_fade(d: Dia) -> list[dict]:
    gap = _gap(d)
    if gap is None:
        return []
    direcao = -1 if gap > 0 else 1
    return _a_mercado_0905(d, direcao, STOP_GAP, alvo=d.fech_ant, limite=d.h("12:00"))


@estrategia("GAP_CONT")
def gap_cont(d: Dia) -> list[dict]:
    gap = _gap(d)
    if gap is None:
        return []
    direcao = 1 if gap > 0 else -1
    return _a_mercado_0905(d, direcao, STOP_GAP)


def _entrada_limitada(d: Dia, nivel: float, lado: int, de: pd.Timestamp, ate: pd.Timestamp):
    """Ordem limitada no nivel em barras que comecam em [de, ate). Compra (lado +1): executa
    quando a minima <= nivel, pelo nivel ou pela abertura se ela ja abriu abaixo. Venda (-1):
    maxima >= nivel, pelo nivel ou pela abertura se ja abriu acima. Devolve (inicio da barra,
    preco) ou None."""
    b = d.entre(de, min(ate, d.t_fim - UM_MIN))
    if b.empty:
        return None
    bate = (b["low"].to_numpy() <= nivel) if lado > 0 else (b["high"].to_numpy() >= nivel)
    if not bate.any():
        return None
    i = int(np.argmax(bate))
    ab = float(b["open"].iloc[i])
    preco = min(nivel, ab) if lado > 0 else max(nivel, ab)
    return b["t"].iloc[i], preco


@estrategia("GAP_FECHADO")
def gap_fechado(d: Dia) -> list[dict]:
    gap = _gap(d)
    if gap is None:
        return []
    direcao = 1 if gap > 0 else -1     # gap de alta: compra no fechamento anterior; de baixa: vende
    toque = _entrada_limitada(d, d.fech_ant, direcao, d.h("09:05"), d.h("13:00"))
    if not toque:
        return []
    t_barra, ent = toque
    stop = ent - direcao * STOP_FECHADO * d.amp20
    saida = d.sair(direcao, t_barra, ent, stop=stop, entrada_na_barra=True)
    return [d.operacao(direcao, t_barra, ent, saida)]


@estrategia("VWAP_REV")
def vwap_rev(d: Dia) -> list[dict]:
    a = d.amp20
    for h in pd.date_range(d.h("11:00"), d.h("16:00"), freq="5min"):
        if h >= d.t_fim:
            break
        p, v = d.preco(h), d.vwap(h)
        if not (np.isfinite(p) and np.isfinite(v)):
            continue
        if p > v + DESVIO_VWAP * a:
            direcao = -1
        elif p < v - DESVIO_VWAP * a:
            direcao = 1
        else:
            continue
        stop = p - direcao * STOP_VWAP * a
        saida = d.sair(direcao, h, p, stop=stop, alvo=v, limite=d.h("17:00"))
        return [d.operacao(direcao, h, p, saida)]   # 1 por dia
    return []
