"""E5-E7 e E9 (gaps e VWAP) em pregoes sinteticos. A = 2000: 0,15 A = 300, 0,2 A = 400, 0,35 A = 700."""

import numpy as np
import pytest

from cardume_validacao import lote
from cardume_validacao.estrategias import gaps_vwap  # noqa: F401
from lote_util import fazer_dia, minutos

TOTAL = minutos("09:00")    # 565 barras de 1 min, 09:00 a 18:24


def _caminho(p0, pedacos=()):
    """Primeiro fechamento p0 (09:00); depois rampas lineares [(minutos, preco_final), ...];
    completa o dia repetindo o ultimo preco."""
    out, p = [p0], p0
    for n, alvo in pedacos:
        out.extend(np.linspace(p, alvo, n + 1)[1:])
        p = alvo
    out.extend([p] * (TOTAL - len(out)))
    assert len(out) == TOTAL
    return np.round(np.array(out, float), 6)


def _op(nome, d):
    ops = lote.ESTRATEGIAS[nome](d)
    assert len(ops) == 1
    return ops[0]


# --- E5 GAP_FADE ---------------------------------------------------------------------

def test_gap_fade_gap_de_alta_vende_e_sai_no_alvo():
    # abre 100000 com fechamento anterior 99500 (gap +500 >= 300); as 09:05 cai ate 99400
    d = fazer_dia(_caminho(100000, [(4, 100000), (30, 99400)]), fech_ant=99500)
    o = _op("GAP_FADE", d)
    assert o["dir"] == -1 and o["h_ent"] == d.h("09:05") and o["ent"] == 100000
    assert o["motivo"] == "alvo" and o["sai"] == 99500


def test_gap_fade_gap_de_baixa_compra_e_toma_stop():
    d = fazer_dia(_caminho(100000, [(4, 100000), (50, 99000)]), fech_ant=100500)
    o = _op("GAP_FADE", d)
    assert o["dir"] == 1 and o["ent"] == 100000
    assert o["motivo"] == "stop" and o["sai"] == 99700


def test_gap_fade_sai_as_12h_e_entra_a_p_0905():
    # nos primeiros 5 min sobe para 100100: a entrada e P(09:05), nao a abertura
    d = fazer_dia(_caminho(100000, [(4, 100100)]), fech_ant=99500)
    o = _op("GAP_FADE", d)
    assert o["dir"] == -1 and o["ent"] == 100100
    assert o["motivo"] == "horario" and o["h_sai"] == d.h("12:00") and o["sai"] == 100100


def test_gap_fade_e_cont_nao_operam_com_gap_pequeno():
    d = fazer_dia(_caminho(100000, [(4, 100000), (30, 99000)]), fech_ant=99800)   # gap 200 < 300
    assert lote.ESTRATEGIAS["GAP_FADE"](d) == []
    assert lote.ESTRATEGIAS["GAP_CONT"](d) == []
    assert lote.ESTRATEGIAS["GAP_FECHADO"](d) == []


# --- E6 GAP_CONT ---------------------------------------------------------------------

def test_gap_cont_a_favor_do_gap_ate_o_fim_do_dia():
    d = fazer_dia(_caminho(100000, [(4, 100050), (200, 101000)]), fech_ant=99500)
    o = _op("GAP_CONT", d)
    assert o["dir"] == 1 and o["ent"] == 100050 and o["h_ent"] == d.h("09:05")
    assert o["motivo"] == "fim do dia" and o["saida_leilao"] and o["sai"] == d.p_fim == 101000


def test_gap_cont_gap_de_baixa_vende_e_toma_stop():
    d = fazer_dia(_caminho(100000, [(4, 100000), (50, 101000)]), fech_ant=100500)
    o = _op("GAP_CONT", d)
    assert o["dir"] == -1 and o["ent"] == 100000
    assert o["motivo"] == "stop" and o["sai"] == 100300


# --- E7 GAP_FECHADO ------------------------------------------------------------------

def test_gap_fechado_compra_no_fechamento_anterior_e_fica_ate_o_fim():
    # gap de alta; cai ate 99500 (fech_ant) e volta a subir
    d = fazer_dia(_caminho(100000, [(4, 100000), (25, 99500), (100, 100500)]), fech_ant=99500)
    o = _op("GAP_FECHADO", d)
    assert o["dir"] == 1 and o["ent"] == 99500 and o["h_ent"] == d.h("09:29")
    assert o["motivo"] == "fim do dia" and o["sai"] == 100500


def test_gap_fechado_stop_a_02_A():
    d = fazer_dia(_caminho(100000, [(4, 100000), (25, 99500), (50, 98500)]), fech_ant=99500)
    o = _op("GAP_FECHADO", d)
    assert o["dir"] == 1 and o["ent"] == 99500
    assert o["motivo"] == "stop" and o["sai"] == 99100


def test_gap_fechado_gap_de_baixa_vende():
    d = fazer_dia(_caminho(100000, [(4, 100000), (25, 100500), (50, 100000)]), fech_ant=100500)
    o = _op("GAP_FECHADO", d)
    assert o["dir"] == -1 and o["ent"] == 100500
    assert o["motivo"] == "fim do dia" and o["sai"] == 100000


def test_gap_fechado_barra_que_ja_abre_alem_do_nivel_executa_na_abertura():
    # as 09:03 despenca para 99300; a barra das 09:05 (primeira valida) ja abre abaixo de 99500
    d = fazer_dia(_caminho(100000, [(2, 100000), (1, 99300)]), fech_ant=99500)
    o = _op("GAP_FECHADO", d)
    assert o["dir"] == 1 and o["h_ent"] == d.h("09:05") and o["ent"] == 99300
    assert o["motivo"] == "fim do dia" and o["sai"] == 99300


def test_gap_fechado_so_vale_ate_as_13h():
    # so volta ao fechamento anterior depois das 13:00: nao opera
    d = fazer_dia(_caminho(100000, [(4, 100000), (240, 100000), (30, 99000)]), fech_ant=99500)
    assert lote.ESTRATEGIAS["GAP_FECHADO"](d) == []


def test_gap_fechado_entrada_na_barra_so_checa_stop():
    # a barra que toca o nivel vai ate 99000 (abaixo do stop 99100): stop na propria barra, pelo stop
    d = fazer_dia(_caminho(100000, [(4, 100000), (1, 99000)]), fech_ant=99500)
    o = _op("GAP_FECHADO", d)
    assert o["h_ent"] == d.h("09:05") and o["ent"] == 99500
    assert o["motivo"] == "stop" and o["sai"] == 99100 and o["h_sai"] == d.h("09:06")


# --- E9 VWAP_REV ---------------------------------------------------------------------

def test_vwap_rev_vende_acima_da_vwap_e_sai_no_alvo():
    # 100000 ate 11:29; salta para 101000 as 11:30; volta para 100000 as 12:00
    p = _caminho(100000, [(149, 100000), (1, 101000), (29, 101000), (1, 100000)])
    d = fazer_dia(p)
    h = d.h("11:35")
    v = d.vwap(h)
    assert d.preco(d.h("11:30")) == 100000 and d.preco(h) - v > 700
    o = _op("VWAP_REV", d)
    assert o["dir"] == -1 and o["h_ent"] == h and o["ent"] == 101000
    assert o["motivo"] == "alvo" and o["sai"] == pytest.approx(v) and o["h_sai"] == d.h("12:01")   # barra das 12:00 toca o alvo


def test_vwap_rev_compra_abaixo_da_vwap_e_toma_stop():
    p = _caminho(100000, [(149, 100000), (1, 99000), (29, 99000), (1, 98000)])
    d = fazer_dia(p)
    o = _op("VWAP_REV", d)
    assert o["dir"] == 1 and o["h_ent"] == d.h("11:35") and o["ent"] == 99000
    assert o["motivo"] == "stop" and o["sai"] == 98700


def test_vwap_rev_sai_as_17h():
    p = _caminho(100000, [(149, 100000), (1, 101000)])
    d = fazer_dia(p)
    o = _op("VWAP_REV", d)
    assert o["dir"] == -1 and o["ent"] == 101000
    assert o["motivo"] == "horario" and o["h_sai"] == d.h("17:00") and o["sai"] == 101000


def test_vwap_rev_sem_sinal():
    # dia parado
    assert lote.ESTRATEGIAS["VWAP_REV"](fazer_dia(_caminho(100000))) == []
    # salto as 10:00: as 11:00 a VWAP ja acompanhou e o afastamento fica < 0,35 A
    d = fazer_dia(_caminho(100000, [(59, 100000), (1, 101000)]))
    assert d.preco(d.h("11:00")) - d.vwap(d.h("11:00")) < 700
    assert lote.ESTRATEGIAS["VWAP_REV"](d) == []
    # salto depois das 16:00: fora da janela de decisao
    d = fazer_dia(_caminho(100000, [(429, 100000), (1, 102000)]))
    assert lote.ESTRATEGIAS["VWAP_REV"](d) == []
