"""E10-E12: indicadores em 5 min e a NAV sem almoco (ver o pre-registro do lote).

E10 RSI2_5M e E11 SETUP_91 sao estrategias do motor (Dia -> operacoes).
E12 NAV_SEM_ALMOCO precisa das faixas de ruido dos 14 pregoes anteriores, que um Dia
nao tem: fica como funcao propria sobre noise.preparar (nav_sem_almoco).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .. import noise
from ..lote import Dia, estrategia

CINCO_MIN = pd.Timedelta(minutes=5)


# --- indicadores ------------------------------------------------------------------------

def rsi_wilder(fech: np.ndarray, periodo: int = 2) -> np.ndarray:
    """RSI de Wilder. Primeiro valor depois de `periodo` variacoes (media simples delas);
    depois media de Wilder: m = (m_ant * (periodo - 1) + x) / periodo.
    Sem perdas na media: 100 (ou 50 se tambem nao houve ganhos)."""
    c = np.asarray(fech, float)
    out = np.full(c.size, np.nan)
    if c.size <= periodo:
        return out
    dif = np.diff(c)
    ganho, perda = np.clip(dif, 0, None), np.clip(-dif, 0, None)
    mg, mp = ganho[:periodo].mean(), perda[:periodo].mean()
    for i in range(periodo, c.size):
        if i > periodo:
            mg = (mg * (periodo - 1) + ganho[i - 1]) / periodo
            mp = (mp * (periodo - 1) + perda[i - 1]) / periodo
        if mp == 0:
            out[i] = 50.0 if mg == 0 else 100.0
        else:
            out[i] = 100.0 - 100.0 / (1.0 + mg / mp)
    return out


def mme(fech: np.ndarray, periodo: int = 9) -> np.ndarray:
    """Media exponencial com alfa = 2/(periodo+1), semeada no primeiro fechamento."""
    c = np.asarray(fech, float)
    out = np.empty(c.size)
    if c.size == 0:
        return out
    a = 2.0 / (periodo + 1)
    out[0] = c[0]
    for i in range(1, c.size):
        out[i] = out[i - 1] + a * (c[i] - out[i - 1])
    return out


def viradas(m: np.ndarray) -> np.ndarray:
    """+1 na barra em que a media vira para cima (sobe depois de cair ou ficar igual),
    -1 quando vira para baixo (cai depois de subir ou ficar igual), 0 senao."""
    v = np.zeros(m.size, int)
    for t in range(2, m.size):
        if m[t] > m[t - 1] and m[t - 1] <= m[t - 2]:
            v[t] = 1
        elif m[t] < m[t - 1] and m[t - 1] >= m[t - 2]:
            v[t] = -1
    return v


# --- E10 RSI2_5M ------------------------------------------------------------------------

@estrategia("RSI2_5M")
def rsi2_5m(d: Dia) -> list[dict]:
    """Decisao no fechamento de cada barra de 5 min (h = inicio + 5 min, preco = fechamento
    da barra = P(h)), com h em [10:00, 17:00]. RSI < 10 compra, > 90 vende. Sai no
    fechamento da primeira barra seguinte com RSI >= 50 (comprado) ou <= 50 (vendido),
    no stop de 0,10 A checado minuto a minuto, ou as 17:30. Uma posicao por vez."""
    b = d.m5()
    if b.empty:
        return []
    fech_h = b.index + CINCO_MIN                 # horario de fechamento de cada barra
    c = b["close"].to_numpy(float)
    r = rsi_wilder(c, 2)
    ini, fim, h_max = d.h("10:00"), d.h("17:00"), d.h("17:30")
    ops, livre_apos = [], None
    for j in range(len(b)):
        h = fech_h[j]
        if h < ini or h > fim or np.isnan(r[j]):
            continue
        if livre_apos is not None and h <= livre_apos:
            continue
        if r[j] < 10:
            direcao = 1
        elif r[j] > 90:
            direcao = -1
        else:
            continue
        ent = c[j]
        limite = h_max
        for x in range(j + 1, len(b)):
            if fech_h[x] > h_max:
                break
            if (direcao > 0 and r[x] >= 50) or (direcao < 0 and r[x] <= 50):
                limite = fech_h[x]
                break
        saida = d.sair(direcao, h, ent, stop=ent - direcao * 0.10 * d.amp20, limite=limite)
        ops.append(d.operacao(direcao, h, ent, saida))
        livre_apos = saida["h_sai"]
    return ops


# --- E11 SETUP_91 -----------------------------------------------------------------------

@estrategia("SETUP_91")
def setup_91(d: Dia) -> list[dict]:
    """Larry Williams 9.1 em 5 min. Virada da MME(9) para cima na barra t (fechando entre
    09:30 e 17:00): compra stop na maxima de t + 1 tick, valida so na barra seguinte;
    stop na minima de t - 1 tick; sai no fechamento da primeira barra (a partir da barra
    da entrada) em que a media vira para baixo, ou no fim do dia. Venda simetrica.
    Uma posicao por vez: so vale sinal de barra que fecha no horario da saida ou depois."""
    b = d.m5()
    if len(b) < 3:
        return []
    tick = d.mercado.tick
    inicio = b.index
    fech_h = inicio + CINCO_MIN
    vir = viradas(mme(b["close"].to_numpy(float), 9))
    hi, lo = b["high"].to_numpy(float), b["low"].to_numpy(float)
    ini, fim = d.h("09:30"), d.h("17:00")
    ops, livre_apos = [], None
    for t in range(len(b)):
        direcao = int(vir[t])
        h = fech_h[t]
        if direcao == 0 or h < ini or h > fim:
            continue
        if livre_apos is not None and h < livre_apos:
            continue
        nivel = hi[t] + tick if direcao > 0 else lo[t] - tick
        stop = lo[t] - tick if direcao > 0 else hi[t] + tick
        exec_ = d.entrada_stop(nivel, direcao, h, h + CINCO_MIN)
        if exec_ is None:
            continue
        t_barra, ent = exec_
        limite = None
        for x in range(t + 1, len(b)):
            if vir[x] == -direcao:
                limite = fech_h[x]
                break
        saida = d.sair(direcao, t_barra, ent, stop=stop, limite=limite, entrada_na_barra=True)
        ops.append(d.operacao(direcao, t_barra, ent, saida))
        livre_apos = saida["h_sai"]
    return ops


# --- E12 NAV_SEM_ALMOCO -----------------------------------------------------------------

SEM_ENTRADA = tuple(pd.Timedelta(hours=h, minutes=m) for h, m in
                    ((12, 30), (13, 0), (13, 30), (14, 0), (14, 30), (15, 0)))


def simular_nav_sem_almoco(dia: dict, bloqueio=SEM_ENTRADA) -> list[tuple]:
    """Copia da NAV de noise.simular, sem entradas novas nos horarios de `bloqueio`
    (horario do dia, como Timedelta). Saidas normais. Devolve
    (direcao, entrada, saida, k_entrada, k_saida) com k_saida None = fim do dia."""
    bloq = set(bloqueio)
    ops, pos, entrada, k_ent = [], 0, 0.0, 0
    for k, p in enumerate(dia["precos"]):
        saiu_agora = False
        if pos != 0:
            if pos > 0 and p < max(dia["teto"][k], dia["vwap"][k]):
                ops.append((1, entrada, p, k_ent, k)); pos, saiu_agora = 0, True
            elif pos < 0 and p > min(dia["piso"][k], dia["vwap"][k]):
                ops.append((-1, entrada, p, k_ent, k)); pos, saiu_agora = 0, True
        if pos == 0 and not saiu_agora and (dia["horas"][k] - dia["dia"]) not in bloq:
            if p > dia["teto"][k]:
                pos, entrada, k_ent = 1, p, k
            elif p < dia["piso"][k]:
                pos, entrada, k_ent = -1, p, k
    if pos != 0:
        ops.append((pos, entrada, dia["p_fim"], k_ent, None))
    return ops


def operacoes_nav(dias: list[dict], simulador) -> pd.DataFrame:
    """Operacoes no formato do lote a partir de um simulador com indices."""
    linhas = []
    for d in dias:
        for direcao, ent, sai, k_ent, k_sai in simulador(d):
            fim = k_sai is None
            linhas.append({"dia": d["dia"], "dir": int(direcao), "h_ent": d["horas"][k_ent], "ent": float(ent),
                           "h_sai": d["t_fim"] if fim else d["horas"][k_sai], "sai": float(sai),
                           "motivo": "fim do dia" if fim else "horario", "saida_leilao": bool(fim)})
    return pd.DataFrame(linhas, columns=["dia", "dir", "h_ent", "ent", "h_sai", "sai", "motivo", "saida_leilao"])


def nav_sem_almoco(barras: pd.DataFrame, fim=None, rolagem_f=None) -> tuple[pd.DataFrame, list]:
    """E12: operacoes da NAV sem entradas das 12:30 as 15:00 e os pregoes validos
    (os mesmos da NAV: noise.preparar, com os 14 primeiros so para a faixa)."""
    dias, _ = noise.preparar(barras, fim_f=fim, rolagem_f=rolagem_f)
    return operacoes_nav(dias, simular_nav_sem_almoco), [d["dia"] for d in dias]
