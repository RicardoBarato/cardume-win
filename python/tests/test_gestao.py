"""Testes do estudo de gestao (docs/pesquisa/2026-12-preregistro-gestao.md)."""

import numpy as np
import pandas as pd

from cardume_validacao import gestao
from lote_util import fazer_dia


def _barras(precos):
    c = np.asarray(precos, float)
    o = np.r_[c[0], c[:-1]]
    return o, np.maximum(o, c), np.minimum(o, c), c


def test_stop_e_alvo_fixos_compra_e_venda():
    o, h, l, c = _barras([100, 101, 102, 95, 90, 110])
    # compra em 100 checando desde a barra 1: stop 5 -> toca 95 na barra 3
    b, k = gestao.simular(o, h, l, 120.0, [1], [100.0], [1], 5.0, 50.0)
    assert b[0] == -5.0 and k[0] == 3
    # venda em 100: alvo 5 -> a barra 3 vai de 102 a 95, sai a 95, ganho 5
    b, k = gestao.simular(o, h, l, 120.0, [1], [100.0], [-1], 50.0, 5.0)
    assert b[0] == 5.0 and k[0] == 3


def test_stop_ganha_do_alvo_na_mesma_barra_e_gap_sai_pela_abertura():
    o = np.array([100.0, 100.0]); h = np.array([100.0, 120.0]); l = np.array([100.0, 80.0])
    b, _ = gestao.simular(o, h, l, 100.0, [1], [100.0], [1], 10.0, 10.0)
    assert b[0] == -10.0
    o, h, l, c = _barras([100, 100, 80])         # abre a 100, cai ate 80: stop de 5 sai a 95
    o[2] = 85.0; h[2] = 85.0                      # barra abre ja abaixo do stop
    b, _ = gestao.simular(o, h, l, 100.0, [1], [100.0], [1], 5.0, None)
    assert b[0] == -15.0


def test_sem_saida_vai_ao_leilao():
    o, h, l, c = _barras([100, 101, 102])
    b, k = gestao.simular(o, h, l, 130.0, [1, 1], [100.0, 100.0], [1, -1], None, None)
    assert list(b) == [30.0, -30.0] and list(k) == [3, 3]


def test_stop_movel_sobe_e_nao_recua():
    # compra em 100, stop movel de 10: maxima vai a 130 -> stop 120; depois cai a 118
    o, h, l, c = _barras([100, 110, 130, 125, 118, 90])
    b, k = gestao.simular(o, h, l, 0.0, [1], [100.0], [1], 10.0, None, movel=True)
    assert b[0] == 20.0 and k[0] == 4
    # venda espelhada
    o2, h2, l2, c2 = _barras([-x for x in [100, 110, 130, 125, 118, 90]])
    b, _ = gestao.simular(o2, h2, l2, 0.0, [1], [-100.0], [-1], 10.0, None, movel=True)
    assert b[0] == 20.0


def test_stop_movel_so_sobe_depois_da_barra():
    # na mesma barra a maxima vai a 130 e a minima a 105: o stop ainda e 90, nao sai
    o = np.array([100.0, 100.0, 125.0]); h = np.array([100.0, 130.0, 125.0]); l = np.array([100.0, 105.0, 115.0])
    b, k = gestao.simular(o, h, l, 200.0, [1], [100.0], [1], 10.0, None, movel=True)
    assert k[0] == 2 and b[0] == 20.0


def test_embaralhar_preserva_amplitudes_e_variacao_total():
    rng = np.random.default_rng(0)
    c = 1000 + np.cumsum(rng.normal(0, 5, 300))
    o = np.r_[1000.0, c[:-1]] + rng.normal(0, 1, 300)
    h = np.maximum(o, c) + 2; l = np.minimum(o, c) - 2
    po, ph, pl, pc, pf = gestao.embaralhar(o, h, l, c, c[-1] + 7, np.random.default_rng(1))
    assert np.allclose(sorted(h - l), sorted(ph - pl))
    assert np.isclose(pc[-1], c[-1]) and np.isclose(pf, c[-1] + 7)


def test_parada_opcional_em_passeio_aleatorio():
    """Num passeio aleatorio, todas as regras tem bruto medio ~0 e D ~0."""
    rng = np.random.default_rng(3)
    dias = []
    for k in range(40):
        p = 100000 + np.cumsum(rng.choice([-5.0, 5.0], 560) * rng.integers(1, 6, 560))
        dias.append(fazer_dia(p, dia=str(pd.Timestamp("2025-03-03") + pd.Timedelta(days=k))[:10], amp20=1500.0))
    diario = gestao.parte_a(dias, n_entradas=50, n_placebo=5)
    res = gestao.avaliar_a(diario)
    assert set(res["regra"]) == {r.nome for r in gestao.REGRAS}
    assert (res["bruto_r"].abs() < 0.1).all()
    assert (res["D"].abs() < 0.1).all()
    assert not res["passa"].any()


def test_medida_em_r():
    r = gestao.REGRAS[1]
    assert r.r_pts(2000.0) == 200.0
    assert gestao.REGRAS[0].r_pts(2000.0) == 1000.0
