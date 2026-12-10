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


@estrategia("ORB_V30")
def orb_v30(d: Dia) -> list[dict]:
    return _faixa_e_gatilho(d, d.h("10:00"), d.h("10:30"), d.h("13:00"), 0.5)


def horario_de_verao_eua(dia: pd.Timestamp) -> bool:
    """Do segundo domingo de marco ao primeiro domingo de novembro (regra americana desde 2007)."""
    mar = pd.Timestamp(dia.year, 3, 1)
    inicio = mar + pd.Timedelta(days=(6 - mar.weekday()) % 7 + 7)
    nov = pd.Timestamp(dia.year, 11, 1)
    fim = nov + pd.Timedelta(days=(6 - nov.weekday()) % 7)
    return inicio <= dia.normalize() < fim


def abertura_ny(d: Dia) -> pd.Timestamp:
    """Abertura da NYSE (09:30 em Nova York) no horario de Brasilia: 10:30 no horario de
    verao americano e 11:30 fora dele (adendo 1 do pre-registro do lote)."""
    return d.h("10:30") if horario_de_verao_eua(d.dia) else d.h("11:30")


@estrategia("NY_ORB")
def ny_orb(d: Dia) -> list[dict]:
    fim_faixa = abertura_ny(d) + pd.Timedelta(minutes=30)
    return _faixa_e_gatilho(d, d.h("10:00"), fim_faixa, d.h("15:00"), 0.6)


@estrategia("ORB5")
def orb5(d: Dia) -> list[dict]:
    barra = d.entre(d.h("10:00"), d.h("10:05"))
    if barra.empty or d.preco(d.h("10:05")) != d.preco(d.h("10:05")):
        return []
    ab, fe = float(barra["open"].iloc[0]), d.preco(d.h("10:05"))
    if fe == ab:
        return []
    direcao = 1 if fe > ab else -1
    tick = d.mercado.tick
    stop = float(barra["low"].min()) - tick if direcao > 0 else float(barra["high"].max()) + tick
    risco = abs(fe - stop)
    saida = d.sair(direcao, d.h("10:05"), fe, stop=stop, alvo=fe + direcao * 10 * risco)
    return [d.operacao(direcao, d.h("10:05"), fe, saida)]


@estrategia("ROMPE_ANT")
def rompe_ant(d: Dia) -> list[dict]:
    if not (d.min_ant <= d.abertura <= d.max_ant):
        return []
    return _rompimento(d, d.max_ant, d.min_ant, d.h("09:30"), d.h("16:00"), stop_fixo=0.25 * d.amp20)
