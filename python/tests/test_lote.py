"""Motor do lote e a estrategia de referencia (E1)."""

import numpy as np
import pandas as pd

from cardume_validacao import lote
from cardume_validacao.estrategias import rompimentos  # noqa: F401
from lote_util import fazer_dia, minutos


def _serie(pedacos):
    """Concatena rampas lineares: [(minutos, preco_final), ...] a partir de 100000."""
    p, out = 100000.0, []
    for n, alvo in pedacos:
        out.extend(np.linspace(p, alvo, n + 1)[1:])
        p = alvo
    return np.array(out)


def test_orb_f30_compra_no_rompimento_e_sai_no_leilao():
    total = minutos("09:00")
    # faixa 99900-100100 na 1a meia hora; rompe para cima as 10:00; sobe ate o fim
    p = _serie([(10, 100100), (10, 99900), (10, 100000), (30, 100000), (30, 100400), (total - 90, 101000)])
    d = fazer_dia(p)
    ops = lote.ESTRATEGIAS["ORB_F30"](d)
    assert len(ops) == 1
    o = ops[0]
    assert o["dir"] == 1 and o["ent"] == 100105 and o["saida_leilao"] and o["sai"] == d.p_fim


def test_orb_f30_stop_no_outro_lado_e_faixa_larga():
    total = minutos("09:00")
    p = _serie([(10, 100100), (10, 99900), (10, 100000), (20, 100200), (40, 99000), (total - 90, 99000)])
    d = fazer_dia(p)
    o = lote.ESTRATEGIAS["ORB_F30"](d)[0]
    assert o["dir"] == 1 and o["motivo"] == "stop" and o["sai"] == 99895
    # faixa maior que 0,5 A: nao opera
    assert lote.ESTRATEGIAS["ORB_F30"](fazer_dia(p, amp20=300.0)) == []


def test_sair_alvo_stop_e_horario():
    total = minutos("09:00")
    p = _serie([(60, 100000), (60, 100600), (total - 120, 100600)])
    d = fazer_dia(p)
    s = d.sair(1, d.h("10:00"), 100000, stop=99500, alvo=100300)
    assert s["motivo"] == "alvo" and s["sai"] == 100300
    s = d.sair(-1, d.h("10:00"), 100000, stop=100200)
    assert s["motivo"] == "stop" and s["sai"] == 100200
    s = d.sair(1, d.h("10:00"), 100000, limite=d.h("10:30"))
    assert s["motivo"] == "horario" and s["sai"] == d.preco(d.h("10:30"))
    assert d.sair(1, d.h("10:00"), 100000)["saida_leilao"]


def test_preparar_e_avaliar_com_passeio_aleatorio():
    from test_validacao import _barras_tendencia
    dias, excl = lote.preparar(_barras_tendencia(160, 0.0, 9))
    assert len(dias) > 100 and any("historico" in e for e in excl)
    assert all(np.isfinite(d.amp20) and d.amp20 > 0 for d in dias)
    res = lote.avaliar(lote.rodar(dias, ["ORB_F30"]), dias, lote.WIN, n_testes=20)
    assert {"acerto", "payoff", "fator_lucro", "dsr", "p_holm", "total_reais"} <= set(res.columns)
