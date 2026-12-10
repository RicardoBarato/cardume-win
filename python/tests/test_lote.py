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


def test_orb_v30_ny_orb_orb5_rompe_ant():
    total = minutos("09:00")
    # parado ate 10:00; faixa 10:00-10:30 de 99900 a 100100; rompe para baixo as 11:00
    p = _serie([(60, 100000), (10, 100100), (10, 99900), (10, 100000), (30, 100000), (30, 99500),
                (total - 150, 99500)])
    d = fazer_dia(p)
    o = lote.ESTRATEGIAS["ORB_V30"](d)[0]
    assert o["dir"] == -1 and o["ent"] == 99895 and o["saida_leilao"]
    # ORB5: barra das 10:00 sobe (100000 -> 100050): compra a P(10:05), stop na minima - 1 tick
    o = lote.ESTRATEGIAS["ORB5"](d)[0]
    assert o["dir"] == 1 and o["ent"] == d.preco(d.h("10:05"))
    assert o["motivo"] == "stop" and o["sai"] == 100000 - 5
    # 10/03/2026 esta no horario de verao americano: NY 10:30, faixa 10:00-11:00, a queda das 11:00 rompe
    o = lote.ESTRATEGIAS["NY_ORB"](d)[0]
    assert o["dir"] == -1 and o["ent"] == 99895
    # fora do horario de verao: NY 11:30, faixa 10:00-12:00 inclui a queda; sem rompimento depois
    assert lote.ESTRATEGIAS["NY_ORB"](fazer_dia(p, dia="2026-01-13")) == []
    assert lote.ESTRATEGIAS["NY_ORB"].__module__.endswith("rompimentos")
    # ROMPE_ANT: abertura dentro da faixa anterior (99500-100500 por padrao); minima anterior nunca rompida
    assert lote.ESTRATEGIAS["ROMPE_ANT"](d) == []
    d2 = fazer_dia(p, min_ant=99800, max_ant=100500)
    o = lote.ESTRATEGIAS["ROMPE_ANT"](d2)[0]
    assert o["dir"] == -1 and o["ent"] == 99795 and o["sai"] == d2.p_fim
    # abertura fora da faixa anterior: nao opera
    assert lote.ESTRATEGIAS["ROMPE_ANT"](fazer_dia(p, min_ant=100100, max_ant=100500)) == []


def test_horario_de_verao_eua():
    from cardume_validacao.estrategias.rompimentos import horario_de_verao_eua
    assert not horario_de_verao_eua(pd.Timestamp("2026-03-06"))
    assert horario_de_verao_eua(pd.Timestamp("2026-03-09"))      # 2o domingo: 08/03
    assert horario_de_verao_eua(pd.Timestamp("2026-10-30"))
    assert not horario_de_verao_eua(pd.Timestamp("2026-11-02"))  # 1o domingo: 01/11
    assert horario_de_verao_eua(pd.Timestamp("2024-07-15")) and not horario_de_verao_eua(pd.Timestamp("2024-12-10"))


def test_wdo_sessao_e_rolagem():
    dia = pd.Timestamp("2025-03-04")
    t = pd.Series(dia + pd.to_timedelta(np.arange(0, 570), unit="min") + pd.Timedelta(hours=9))
    assert lote.fim_sessao_wdo(dia, t) == dia + pd.Timedelta(hours=18, minutes=30)
    assert lote.fim_sessao_wdo(dia, t[t < dia + pd.Timedelta(hours=18)]) == dia + pd.Timedelta(hours=18)
    dias = list(pd.bdate_range("2025-02-26", "2025-03-07"))
    assert lote.rolagem_wdo(dias) == {pd.Timestamp("2025-02-26"), pd.Timestamp("2025-02-27"),
                                      pd.Timestamp("2025-03-03"), pd.Timestamp("2025-03-04")}


def test_cli_importa():
    from cardume_validacao import cli
    assert callable(cli.main)
