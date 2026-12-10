"""Testes do estudo de varrida (docs/pesquisa/2026-12-preregistro-varrida.md)."""

import numpy as np
import pandas as pd

from cardume_validacao import varrida
from lote_util import fazer_dia


def _mins(n, inicio=9 * 60):
    return np.arange(n) + inicio


def test_detecta_varrida_de_topo_e_rompimento_que_segue():
    n = 100
    h = np.full(n, 100.0); c = np.full(n, 99.0)
    mins = _mins(n, 9 * 60 + 50)          # barra 10 = 10:00
    h[20] = 110.0; c[20:23] = 108.0       # rompe 100 + 0,03*200 = 106 e fica acima
    c[23] = 98.0                          # volta 3 barras depois
    ev = varrida.detectar(h, c, mins, "N2_DIA", 200.0)
    assert ev[0][:3] == (20, 23, 100.0) and ev[0][3] == 110.0
    # sem volta em 10 barras: rompimento sem varrida
    c2 = c.copy(); c2[20:] = 108.0; h2 = h.copy(); h2[20:] = 109.0
    ev = varrida.detectar(h2, c2, mins, "N2_DIA", 200.0)
    assert ev[0][0] == 20 and ev[0][1] == -1


def test_penetracao_minima_e_horario():
    n = 100
    h = np.full(n, 100.0); c = np.full(n, 99.0)
    mins = _mins(n, 9 * 60 + 50)
    h[20] = 105.0                         # so 5 pts, precisa de 6
    assert varrida.detectar(h, c, mins, "N2_DIA", 200.0) == []
    h[5] = 120.0                          # antes das 10:00 nao conta (mas vira o topo do dia)
    h[20] = 127.0
    ev = varrida.detectar(h, c, mins, "N2_DIA", 200.0)
    assert ev and ev[0][2] == 120.0


def test_ontem_conta_uma_vez_por_dia():
    n = 60
    h = np.full(n, 100.0); c = np.full(n, 99.0)
    mins = _mins(n, 9 * 60 + 30)
    h[[5, 20]] = 130.0
    ev = varrida.detectar(h, c, mins, "N3_ONTEM", 200.0, nivel_ontem=110.0)
    assert len(ev) == 1 and ev[0][0] == 5 and ev[0][1] == 5   # fecha abaixo na propria barra


def test_fundo_espelhado():
    n = 60
    h = np.full(n, 101.0); l = np.full(n, 99.0); c = np.full(n, 100.0); o = c.copy()
    mins = _mins(n, 9 * 60 + 30)
    l[10] = 80.0
    ev = varrida.eventos_dia(o, h, l, c, mins, 200.0, 200.0, 90.0)["N3_ONTEM"]
    assert ev == [(-1, 10, 10, 90.0, 80.0)]


def test_stop_minimo_e_venda_depois_da_varrida_de_topo():
    precos = np.r_[np.full(80, 100000.0), 100100.0, 99950.0, np.full(400, 99950.0)]
    d = fazer_dia(precos, dia="2025-03-10", amp20=2000.0)
    d.max_ant, d.min_ant = 100020.0, 90000.0
    t, o, h, l, c = varrida._continuo(d)
    ev = varrida.eventos_dia(o, h, l, c, varrida._minuto(t, d.dia), d.amp20, d.max_ant, d.min_ant)["N3_ONTEM"]
    assert len(ev) == 1 and ev[0][0] == 1
    cands = varrida._candidatas(d, ev, t, o, h, l, c)
    h_ent, dr, res, dist = cands[0]
    assert dr == -1 and dist == 500.0       # extremo a 150 pts, mas o minimo e 0,25*A


def test_passeio_aleatorio_sem_diferenca():
    rng = np.random.default_rng(5)
    dias = []
    for k in range(30):
        p = 100000 + np.cumsum(rng.choice([-5.0, 5.0], 560) * rng.integers(1, 6, 560))
        d = fazer_dia(p, dia=str(pd.Timestamp("2025-03-03") + pd.Timedelta(days=k))[:10], amp20=800.0)
        dias.append(d)
    diario, eventos = varrida.parte_1(dias, n_placebo=5)
    res = varrida.avaliar_1(diario)
    assert set(res["nivel"]) == set(varrida.NIVEIS)
    assert (res["dif_media"].abs() < 0.08).all()
    assert not res["passa"].any()
    r2, ops = varrida.parte_2(dias, eventos, n_sim=50)
    assert set(r2["regra"]) == set(varrida.REGRAS)
