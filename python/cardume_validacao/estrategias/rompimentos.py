"""E1-E4 e E8: rompimentos de faixa (ver o pre-registro do lote)."""

from __future__ import annotations

import pandas as pd

from ..lote import UM_MIN, Dia, estrategia


def _rompimento(d: Dia, alto: float, baixo: float, de: pd.Timestamp, ate: pd.Timestamp,
                stop_fixo: float | None = None) -> list[dict]:
    """Ordens stop nos dois lados; vale a primeira tocada (1 por dia).
    Stop no outro lado da faixa, ou a distancia fixa stop_fixo (em pontos)."""
    tick = d.mercado.tick
    compra = d.entrada_stop(alto + tick, +1, de, ate)
    venda = d.entrada_stop(baixo - tick, -1, de, ate)
    if compra and venda:
        # se as duas tocam na mesma barra, nao da para saber a ordem: conta a que esta mais perto da abertura da barra
        if compra[0] == venda[0]:
            ab = float(d.entre(compra[0], compra[0] + UM_MIN)["open"].iloc[0])
            escolha = compra if abs(compra[1] - ab) <= abs(ab - venda[1]) else venda
        else:
            escolha = compra if compra[0] < venda[0] else venda
    else:
        escolha = compra or venda
    if not escolha:
        return []
    direcao = 1 if escolha is compra else -1
    t_barra, ent = escolha
    if stop_fixo is not None:
        stop = ent - direcao * stop_fixo
    else:
        stop = (baixo - tick) if direcao > 0 else (alto + tick)
    saida = d.sair(direcao, t_barra, ent, stop=stop, entrada_na_barra=True)
    return [d.operacao(direcao, t_barra, ent, saida)]


def _faixa_e_gatilho(d: Dia, ini: pd.Timestamp, fim: pd.Timestamp, ate: pd.Timestamp, max_a: float) -> list[dict]:
    alto, baixo = d.maxima(ini, fim), d.minima(ini, fim)
    if not (alto == alto and baixo == baixo) or alto - baixo > max_a * d.amp20:
        return []
    return _rompimento(d, alto, baixo, fim, ate)


@estrategia("ORB_F30")
def orb_f30(d: Dia) -> list[dict]:
    return _faixa_e_gatilho(d, d.h("09:00"), d.h("09:30"), d.h("12:00"), 0.5)
