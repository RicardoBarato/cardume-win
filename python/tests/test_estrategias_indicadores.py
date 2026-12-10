"""E10-E12 do lote (indicadores em 5 min e NAV sem almoco), so com dados sinteticos."""

import numpy as np
import pandas as pd
import pytest

from cardume_validacao import lote, noise
from cardume_validacao.estrategias import indicadores as ind
from lote_util import fazer_dia, minutos

CINCO = pd.Timedelta(minutes=5)


def _minutos_de_5(fech5, p0=100000.0, especiais=None):
    """Precos de 1 min a partir das 09:00: cada barra de 5 min vai em linha reta do
    fechamento anterior ate o seu. especiais = {indice da barra: 5 fechamentos de 1 min}."""
    especiais = especiais or {}
    out, p = [], p0
    for k, c in enumerate(fech5):
        out.extend(especiais.get(k, np.linspace(p, c, 6)[1:]))
        p = c
    return np.array(out, float)


def _completa(fech5, total_barras=minutos("09:00") // 5):
    """Completa ate o fim do dia com zigue-zague de +-10 (RSI longe de 10 e 90, sem viradas fortes)."""
    fech5 = list(fech5)
    while len(fech5) < total_barras:
        fech5.append(fech5[-1] + (10 if len(fech5) % 2 else -10))
    return fech5


# --- RSI ------------------------------------------------------------------------------

def test_rsi_wilder_contra_conta_a_mao():
    r = ind.rsi_wilder([10, 11, 10.5, 12, 11], 2)
    # variacoes +1, -0,5, +1,5, -1
    # i=2: mg=0,5 mp=0,25 -> 66,67 | i=3: mg=(0,5+1,5)/2=1 mp=0,125 -> 88,89
    # i=4: mg=0,5 mp=(0,125+1)/2=0,5625 -> 100 - 100/(1+0,8889) = 47,06
    assert np.isnan(r[:2]).all()
    assert r[2:] == pytest.approx([200 / 3, 800 / 9, 100 - 100 / (1 + 0.5 / 0.5625)])
    assert ind.rsi_wilder([5, 6, 7], 2)[2] == 100.0
    assert ind.rsi_wilder([5, 5, 5], 2)[2] == 50.0


def test_rsi2_compra_e_sai_quando_cruza_50():
    base = 100000.0
    z = [base + (10 if k % 2 else -10) for k in range(18)]          # barras 0..17 (fecham 09:05..09:30)
    zig = z                                                          # ate a barra que fecha as 10:30
    fech5 = zig + [zig[-1] - 50, zig[-1] - 100, zig[-1] + 0]         # quedas fecham 10:35 e 10:40; alta 10:45
    fech5 = _completa(fech5)
    d = fazer_dia(_minutos_de_5(fech5, p0=base))
    r = ind.rsi_wilder(np.array(fech5), 2)
    ops = lote.ESTRATEGIAS["RSI2_5M"](d)
    o = ops[0]
    # sinal: primeira barra (fechando a partir das 10:00) com RSI < 10
    j = next(k for k in range(len(r)) if r[k] < 10 and k >= 11)
    assert d.h("09:00") + (j + 1) * CINCO == d.h("10:40") and r[j - 1] >= 10
    assert o["dir"] == 1 and o["h_ent"] == d.h("10:40") and o["ent"] == fech5[j] == d.preco(d.h("10:40"))
    # saida: fechamento da primeira barra seguinte com RSI >= 50
    x = next(k for k in range(j + 1, len(r)) if r[k] >= 50)
    assert o["motivo"] == "horario" and o["h_sai"] == d.h("09:00") + (x + 1) * CINCO
    assert o["sai"] == fech5[x] and not o["saida_leilao"]
    assert all(op["h_ent"] > prev["h_sai"] for prev, op in zip(ops, ops[1:]))


def test_rsi2_vende_e_toma_stop_de_010_A():
    base = 100000.0
    zig = [base + (10 if k % 2 else -10) for k in range(18)]
    # altas de 30 e 70 -> RSI > 90 na 2a, vende; na barra seguinte sobe 300 em linha reta (stop 0,10 A = 200)
    fech5 = _completa(zig + [zig[-1] + 30, zig[-1] + 100, zig[-1] + 400])
    d = fazer_dia(_minutos_de_5(fech5, p0=base), amp20=2000.0)
    o = lote.ESTRATEGIAS["RSI2_5M"](d)[0]
    ent = zig[-1] + 100
    assert o["dir"] == -1 and o["h_ent"] == d.h("10:40") and o["ent"] == ent
    # minutos da barra 10:40: +60, +120, +180, +240 -> o 4o minuto (10:43) passa de ent + 200
    assert o["motivo"] == "stop" and o["sai"] == ent + 200 and o["h_sai"] == d.h("10:44")


def test_rsi2_sem_sinal_fora_do_horario():
    base = 100000.0
    # quedas fortes antes das 10:00 e zigue-zague depois: nenhum sinal das 10:00 as 17:00
    fech5 = _completa([base, base - 100, base - 200, base - 300] + [base - 300 + (10 if k % 2 else -10) for k in range(4)])
    d = fazer_dia(_minutos_de_5(fech5, p0=base))
    assert lote.ESTRATEGIAS["RSI2_5M"](d) == []


# --- SETUP_91 -----------------------------------------------------------------------------

def _fech_91():
    base = 100000.0
    queda = [base - 20 * (k + 1) for k in range(10)]                 # barras 0..9 caindo (fecham ate 09:50)
    vira = queda + [queda[-1] + 100]                                 # barra 10 fecha 09:55: media vira para cima
    return base, vira


def test_setup_91_entrada_na_maxima_mais_tick_e_saida_na_virada_para_baixo():
    base, f = _fech_91()
    c9, c10 = f[9], f[10]
    sobe = f + [c10 + 50, c10 + 100, c10 + 150, c10 + 100, c10 + 20, c10 - 40]
    fech5 = _completa(sobe)
    d = fazer_dia(_minutos_de_5(fech5, p0=base))
    m = ind.mme(np.array(fech5), 9)
    v = ind.viradas(m)
    assert v[10] == 1 and (v[:10] == 0).all()
    assert m[1] == pytest.approx(m[0] + 0.2 * (fech5[1] - m[0]))
    o = lote.ESTRATEGIAS["SETUP_91"](d)[0]
    # compra stop em c10 + 1 tick, executada no 1o minuto da barra das 09:55 (abre em c10, sobe 10 por minuto)
    assert o["dir"] == 1 and o["ent"] == c10 + 5 and o["h_ent"] == d.h("09:55")
    x = next(k for k in range(11, len(v)) if v[k] == -1)
    assert o["motivo"] == "horario" and o["h_sai"] == d.h("09:00") + (x + 1) * CINCO and o["sai"] == fech5[x]
    assert c9 - 5 < min(fech5[11:x + 1])                              # o stop nao foi tocado


def test_setup_91_stop_na_minima_menos_tick_e_ordem_vale_uma_barra():
    base, f = _fech_91()
    c9, c10 = f[9], f[10]
    # barra 11: sobe 10 (executa a c10+5) e despenca abaixo da minima da barra de sinal (c9)
    esp = {11: [c10 + 10, c10 - 200, c10 - 210, c10 - 220, c10 - 230]}
    fech5 = _completa(f + [c10 - 230])
    d = fazer_dia(_minutos_de_5(fech5, p0=base, especiais=esp))
    o = lote.ESTRATEGIAS["SETUP_91"](d)[0]
    assert o["dir"] == 1 and o["ent"] == c10 + 5
    assert o["motivo"] == "stop" and o["sai"] == c9 - 5 and o["h_sai"] == d.h("09:57")

    # a barra seguinte nao passa da maxima + 1 tick: a ordem expira e nao ha compra depois
    fech5 = _completa(f + [c10 - 30, c10 + 200])
    d = fazer_dia(_minutos_de_5(fech5, p0=base))
    ops = lote.ESTRATEGIAS["SETUP_91"](d)
    assert all(not (op["dir"] == 1 and op["h_ent"] < d.h("10:05")) for op in ops)


def test_setup_91_venda_simetrica():
    base = 100000.0
    sobe = [base + 20 * (k + 1) for k in range(10)]
    f = sobe + [sobe[-1] - 100]                                      # vira para baixo, fecha 09:55
    c10 = f[-1]
    fech5 = _completa(f + [c10 - 50, c10 - 100, c10 - 150, c10 - 100, c10 - 20, c10 + 40])
    d = fazer_dia(_minutos_de_5(fech5, p0=base))
    o = lote.ESTRATEGIAS["SETUP_91"](d)[0]
    v = ind.viradas(ind.mme(np.array(fech5), 9))
    x = next(k for k in range(11, len(v)) if v[k] == 1)
    assert o["dir"] == -1 and o["ent"] == c10 - 5 and o["h_ent"] == d.h("09:55")
    assert o["motivo"] == "horario" and o["sai"] == fech5[x]


# --- NAV_SEM_ALMOCO -------------------------------------------------------------------------

def _dia_nav(k_sinal, n=17):
    dia = pd.Timestamp("2026-03-10")
    horas = [dia + pd.Timedelta(hours=9, minutes=30) + i * pd.Timedelta(minutes=30) for i in range(n)]
    precos = np.full(n, 100.0)
    precos[k_sinal:] = 115.0                                         # rompe o teto e fica acima ate o fim
    return {"dia": dia, "horas": horas, "t_fim": dia + pd.Timedelta(hours=18, minutes=25),
            "precos": precos, "vwap": np.full(n, 100.0), "teto": np.full(n, 110.0),
            "piso": np.full(n, 90.0), "p_fim": 120.0}


def _nav(d):
    return noise.simular(d, "NAV", com_indices=True)


def test_nav_sem_almoco_igual_a_nav_fora_do_almoco():
    d = _dia_nav(1)                                                  # sinal as 10:00
    assert ind.simular_nav_sem_almoco(d) == _nav(d) == [(1, 115.0, 120.0, 1, None)]
    o = ind.operacoes_nav([d], ind.simular_nav_sem_almoco).iloc[0]
    assert o["h_ent"] == d["horas"][1] and o["h_sai"] == d["t_fim"] and o["saida_leilao"] and o["motivo"] == "fim do dia"


def test_nav_sem_almoco_bloqueia_entrada_das_13h():
    d = _dia_nav(7)                                                  # 09:30 + 7*30 = 13:00
    assert d["horas"][7] == d["dia"] + pd.Timedelta(hours=13)
    d["precos"][8:] = 100.0                                          # o sinal so existe as 13:00
    assert _nav(d) == [(1, 115.0, 100.0, 7, 8)]
    assert ind.simular_nav_sem_almoco(d) == []
    # se o sinal continua ate as 15:30, entra la (primeiro horario liberado)
    d = _dia_nav(7)
    assert ind.simular_nav_sem_almoco(d) == [(1, 115.0, 120.0, 12, None)]


def test_nav_sem_almoco_saida_normal_no_almoco():
    d = _dia_nav(1)
    d["precos"][8] = 105.0                                           # as 13:30 cai abaixo do teto: sai
    d["precos"][9:] = 100.0
    assert ind.simular_nav_sem_almoco(d) == _nav(d) == [(1, 115.0, 105.0, 1, 8)]
    o = ind.operacoes_nav([d], ind.simular_nav_sem_almoco).iloc[0]
    assert o["motivo"] == "horario" and not o["saida_leilao"] and o["h_sai"] == d["horas"][8]


def test_nav_sem_almoco_nos_dados_sinteticos():
    from test_validacao import _barras_tendencia
    barras = _barras_tendencia(60, 1.5, 3)
    ops, validos = ind.nav_sem_almoco(barras)
    dias, _ = noise.preparar(barras)
    assert validos == [d["dia"] for d in dias] and len(validos) > 30
    assert list(ops.columns) == ["dia", "dir", "h_ent", "ent", "h_sai", "sai", "motivo", "saida_leilao"]
    bloq = set(ind.SEM_ENTRADA)
    assert not any((h - h.normalize()) in bloq for h in ops["h_ent"])
    diferentes = 0
    for d in dias:
        nav = _nav(d)
        meu = ind.simular_nav_sem_almoco(d)
        if any((d["horas"][k] - d["dia"]) in bloq for _, _, _, k, _ in nav):
            diferentes += nav != meu
        else:
            assert meu == nav                                        # sem entrada no almoco: identicos
    assert diferentes > 0
