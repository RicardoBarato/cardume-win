"""Gestao de stop e alvo pela volatilidade (docs/pesquisa/2026-12-preregistro-gestao.md).

Parte A: 6 regras de saida aplicadas a entradas aleatorias, contra um placebo do mesmo dia
com as barras embaralhadas (mesma volatilidade, sem memoria). Parte B: 5 regras no lugar
da saida da NAV.

A simulacao e vetorizada: para cada pregao, uma matriz entradas x barras. Vendas sao
simuladas como compras no preco espelhado (-preco), o que deixa uma logica so.
Convencoes do lote: entrada a P(h) (fechamento da barra anterior a h); stop e alvo
checados a partir da barra que comeca em h; barra que abre alem do nivel sai pela
abertura; stop e alvo na mesma barra -> stop; sem saida -> leilao, P(T_fim).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats

from . import metricas, noise
from .fluxo import holm
from .lote import UM_MIN, WIN, Dia, _metricas

SEMENTE_ENTRADAS = 20261210
SEMENTE_PLACEBO = 20261211
N_ENTRADAS = 50
N_PLACEBO = 20
N_TESTES_DSR = 31
DE_MIN, ATE_MIN = 9 * 60 + 30, 16 * 60          # entradas em [09:30, 16:00)


@dataclass(frozen=True)
class Regra:
    nome: str
    stop: float | None      # em A
    alvo: float | None      # em A
    movel: bool = False

    def r_pts(self, amp: float) -> float:
        """1 R em pontos: a distancia do stop (0,5 A na regra sem stop)."""
        return (self.stop if self.stop is not None else 0.5) * amp


REGRAS = [
    Regra("G0_SEM", None, None),
    Regra("G1_CURTO", 0.10, 0.20),
    Regra("G2_MEDIO", 0.25, 0.50),
    Regra("G3_LARGO", 0.50, 1.00),
    Regra("G4_LARGO_SEM_ALVO", 0.50, None),
    Regra("G5_MOVEL", 0.50, None, movel=True),
]
REGRAS_NAV = REGRAS[1:]


# --- simulacao --------------------------------------------------------------------------

def simular(o, h, l, p_fim, j, ent, dirs, stop_pts, alvo_pts, movel=False):
    """Saidas de varias posicoes no mesmo pregao.

    o, h, l: barras do pregao continuo (1-D, n barras). p_fim: preco do leilao.
    j: indice da primeira barra checada de cada posicao. ent: preco de entrada. dirs: +1/-1.
    stop_pts / alvo_pts: distancias em pontos (None = sem). Devolve (bruto em pontos,
    indice da barra de saida, n = leilao)."""
    o, h, l = (np.asarray(x, float) for x in (o, h, l))
    j, ent, dirs = np.asarray(j), np.asarray(ent, float), np.asarray(dirs, float)
    n, m = o.size, j.size
    # espelha as vendas: comprar -p equivale a vender p
    sgn = dirs[:, None]
    O = sgn * o[None, :]
    H = np.where(sgn > 0, h[None, :], -l[None, :])
    L = np.where(sgn > 0, l[None, :], -h[None, :])
    E = dirs * ent
    F = dirs * p_fim
    valido = np.arange(n)[None, :] >= j[:, None]
    saida = F.copy()
    k_sai = np.full(m, n)
    if stop_pts is None:
        return saida - E, k_sai
    if movel:
        hv = np.where(valido, H, -np.inf)
        cm = np.maximum.accumulate(hv, axis=1)
        ant = np.concatenate([np.full((m, 1), -np.inf), cm[:, :-1]], axis=1)
        nivel = np.maximum(E[:, None] - stop_pts, ant - stop_pts)
        bate = valido & (L <= nivel)
        tem = bate.any(axis=1)
        k = np.argmax(bate, axis=1)
        r = np.arange(m)
        px = np.minimum(nivel[r, k], O[r, k])
        saida = np.where(tem, px, saida)
        k_sai = np.where(tem, k, n)
        return saida - E, k_sai
    s = (E - stop_pts)[:, None]
    bate_s = valido & (L <= s)
    ks = np.where(bate_s.any(axis=1), np.argmax(bate_s, axis=1), n)
    if alvo_pts is not None:
        a = (E + alvo_pts)[:, None]
        bate_a = valido & (H >= a)
        ka = np.where(bate_a.any(axis=1), np.argmax(bate_a, axis=1), n)
    else:
        ka = np.full(m, n)
    r = np.arange(m)
    ks_c, ka_c = np.minimum(ks, n - 1), np.minimum(ka, n - 1)
    px_s = np.minimum(E - stop_pts, O[r, ks_c])
    px_a = np.maximum(E + (alvo_pts or 0.0), O[r, ka_c])
    usa_s = (ks < n) & (ks <= ka)
    usa_a = (ka < n) & ~usa_s
    saida = np.where(usa_s, px_s, np.where(usa_a, px_a, saida))
    k_sai = np.where(usa_s, ks, np.where(usa_a, ka, n))
    return saida - E, k_sai


def resultado(regra: Regra, o, h, l, p_fim, j, ent, dirs, amp):
    st = None if regra.stop is None else regra.stop * amp
    al = None if regra.alvo is None else regra.alvo * amp
    return simular(o, h, l, p_fim, j, ent, dirs, st, al, regra.movel)


# --- placebo ----------------------------------------------------------------------------

def embaralhar(o, h, l, c, p_fim, rng):
    """Um pregao sem memoria: as barras sao sorteadas em outra ordem, cada uma levando
    (abertura - fechamento anterior, maxima - abertura, minima - abertura,
    fechamento - abertura). O caminho e reconstruido a partir da primeira abertura; o
    leilao mantem o salto real sobre o ultimo fechamento."""
    o, h, l, c = (np.asarray(x, float) for x in (o, h, l, c))
    c_ant = np.concatenate([[o[0]], c[:-1]])
    gap, dh, dl, dc = o - c_ant, h - o, l - o, c - o
    p = rng.permutation(o.size)
    gap, dh, dl, dc = gap[p], dh[p], dl[p], dc[p]
    c_novo = o[0] + np.cumsum(gap + dc)
    o_novo = np.concatenate([[o[0]], c_novo[:-1]]) + gap
    return o_novo, o_novo + dh, o_novo + dl, c_novo, c_novo[-1] + (p_fim - c[-1])


# --- dados do pregao --------------------------------------------------------------------

def _continuo(d: Dia):
    b = d.entre(d.dia, d.t_fim - UM_MIN)
    return (b["t"].to_numpy(), b["open"].to_numpy(float), b["high"].to_numpy(float),
            b["low"].to_numpy(float), b["close"].to_numpy(float))


def _entradas(t, c, dia, minutos):
    """Para horarios h = dia + minutos: indice da primeira barra checada e P(h)."""
    hs = (dia + pd.to_timedelta(minutos, unit="min")).to_numpy()
    i = np.searchsorted(t, hs, side="left") - 1
    ok = (i >= 0) & (i + 1 < t.size)
    ok &= t[np.clip(i, 0, None)] >= hs - np.timedelta64(10, "m")
    return i + 1, np.where(ok, c[np.clip(i, 0, None)], np.nan), ok


# --- Parte A ----------------------------------------------------------------------------

def parte_a(dias: list[Dia], n_entradas=N_ENTRADAS, n_placebo=N_PLACEBO, custo=WIN.custo_pts):
    rng_e = np.random.default_rng(SEMENTE_ENTRADAS)
    rng_p = np.random.default_rng(SEMENTE_PLACEBO)
    linhas = []
    for d in dias:
        t, o, h, l, c = _continuo(d)
        minutos = rng_e.integers(DE_MIN, ATE_MIN, n_entradas)
        dirs = rng_e.choice([-1, 1], n_entradas)
        j, ent, ok = _entradas(t, c, d.dia, minutos)
        if not ok.any():
            continue
        j, ent, dirs_ok = j[ok], ent[ok], dirs[ok]
        p_fim = d.p_fim
        plac = [embaralhar(o, h, l, c, p_fim, rng_p) for _ in range(n_placebo)]
        for rg in REGRAS:
            r = rg.r_pts(d.amp20)
            bruto, _ = resultado(rg, o, h, l, p_fim, j, ent, dirs_ok, d.amp20)
            pb = []
            for (po, ph, pl, pc, pf) in plac:
                # no placebo a entrada e o fechamento embaralhado da mesma barra
                pent = pc[j - 1]
                b2, _ = resultado(rg, po, ph, pl, pf, j, pent, dirs_ok, d.amp20)
                pb.append(b2.mean())
            linhas.append({"dia": d.dia, "regra": rg.nome, "n": bruto.size, "r_pts": r,
                           "bruto_pts": bruto.mean(), "bruto_r": bruto.mean() / r,
                           "liq_r": (bruto - custo).mean() / r, "placebo_r": float(np.mean(pb)) / r,
                           "acerto": float((bruto - custo > 0).mean()),
                           "ganhos_pts": float((bruto - custo)[bruto - custo > 0].sum()),
                           "perdas_pts": float(-(bruto - custo)[bruto - custo < 0].sum()),
                           "n_ganhos": int((bruto - custo > 0).sum()), "n_perdas": int((bruto - custo < 0).sum()),
                           "custo_r": custo / r})
    return pd.DataFrame(linhas)


def avaliar_a(diario: pd.DataFrame) -> pd.DataFrame:
    out = []
    for nome, g in diario.groupby("regra", sort=False):
        D = (g["bruto_r"] - g["placebo_r"]).to_numpy()
        anos = np.where(g["dia"].dt.year < 2022, 2022, g["dia"].dt.year)
        por_ano = pd.Series(D).groupby(anos).mean()
        t, p = stats.ttest_1samp(D, 0.0)
        gm = g["ganhos_pts"].sum() / max(g["n_ganhos"].sum(), 1)
        pm = g["perdas_pts"].sum() / max(g["n_perdas"].sum(), 1)
        out.append({"regra": nome, "pregoes": len(g), "entradas": int(g["n"].sum()),
                    "r_pts_medio": g["r_pts"].mean(), "bruto_r": g["bruto_r"].mean(),
                    "placebo_r": g["placebo_r"].mean(), "D": D.mean(), "t": t, "p": p,
                    "anos_D_pos": int((por_ano > 0).sum()), "n_anos": int(por_ano.size),
                    **{f"D_{a}": v for a, v in por_ano.items()},
                    "custo_r": g["custo_r"].mean(), "liq_r": g["liq_r"].mean(),
                    "liq_pts": g["bruto_pts"].mean() - WIN.custo_pts,
                    "acerto": float(g["n_ganhos"].sum() / g["n"].sum()), "payoff": gm / pm if pm else np.nan,
                    "fator_lucro": g["ganhos_pts"].sum() / g["perdas_pts"].sum()})
    res = pd.DataFrame(out)
    res["p_holm"] = res["regra"].map(holm(dict(zip(res["regra"], res["p"]))))
    res["passa"] = (res["D"] > 0) & (res["p_holm"] < 0.05) & (res["anos_D_pos"] >= 4) & (res["D"] > res["custo_r"])
    return res


# --- Parte B ----------------------------------------------------------------------------

def sinais_nav(dias_nav: list[dict]) -> dict:
    """Sinais de entrada da NAV original por pregao: lista de (horario, direcao, preco)."""
    out = {}
    for dn in dias_nav:
        ops = noise.simular(dn, "NAV", com_indices=True)
        out[dn["dia"]] = [(dn["horas"][k], int(dr), float(e)) for dr, e, _s, k, _ks in ops]
    return out


def _opcoes(d: Dia, sinais, regra: Regra):
    """Para cada sinal, o resultado (bruto, horario de saida) comprando e vendendo."""
    t, o, h, l, c = _continuo(d)
    hs = np.array([s[0].to_datetime64() for s in sinais])
    j = np.searchsorted(t, hs, side="left")
    ent = np.array([s[2] for s in sinais])
    res = {}
    for dr in (1, -1):
        dirs = np.full(len(sinais), dr)
        b, k = resultado(regra, o, h, l, d.p_fim, j, ent, dirs, d.amp20)
        fim = np.where(k < t.size, t[np.minimum(k, t.size - 1)] + np.timedelta64(1, "m"),
                       np.datetime64(d.t_fim.to_datetime64()))
        res[dr] = (b, fim)
    return hs, res


def _sequencia(hs, res, dirs):
    """Uma posicao por vez: sinal com posicao aberta e ignorado."""
    livre, ops = None, []
    for i, dr in enumerate(dirs):
        if livre is not None and hs[i] < livre:
            continue
        b, fim = res[dr][0][i], res[dr][1][i]
        ops.append((i, dr, b))
        livre = fim
    return ops


def parte_b(dias: list[Dia], sinais: dict, custo=WIN.custo_pts, n_sim=2000):
    por_data = {d.dia: d for d in dias}
    datas = [x for x in sinais if x in por_data]
    rng = np.random.default_rng(SEMENTE_ENTRADAS)
    linhas, ops_todas = [], {}
    for rg in REGRAS_NAV:
        cache, ops = [], []
        for dt in datas:
            s = sinais[dt]
            if not s:
                continue
            d = por_data[dt]
            hs, res = _opcoes(d, s, rg)
            dirs = [x[1] for x in s]
            cache.append((dt, hs, res, len(s)))
            for i, dr, b in _sequencia(hs, res, dirs):
                ops.append({"dia": dt, "dir": dr, "h_ent": s[i][0], "bruto": b, "r_pts": rg.r_pts(d.amp20)})
        o = pd.DataFrame(ops)
        o["liq"] = o["bruto"] - custo
        o["liq_r"] = o["liq"] / o["r_pts"]
        idx = pd.DatetimeIndex(datas)
        por_dia = o.groupby("dia")["liq"].sum().reindex(idx, fill_value=0.0).to_numpy()
        t, p = stats.ttest_1samp(por_dia, 0.0, alternative="greater")
        real = o["liq"].sum()
        sims = np.zeros(n_sim)
        for dt, hs, res, m in cache:
            if m == 1:  # sem sequencia: o sorteio escolhe um dos dois resultados
                sims += np.where(rng.random(n_sim) < 0.5, res[1][0][0], res[-1][0][0]) - custo
                continue
            for k in range(n_sim):
                dirs = rng.choice([-1, 1], m)
                sims[k] += sum(b - custo for _i, _d, b in _sequencia(hs, res, dirs))
        p_alea = float((np.sum(sims >= real) + 1) / (n_sim + 1))
        anos = np.where(idx.year < 2022, 2022, idx.year)
        por_ano = pd.Series(por_dia).groupby(anos).sum()
        linhas.append({"regra": rg.nome, "pregoes": len(idx), "n_ops": len(o),
                       "bruto_op": o["bruto"].mean(), "liquido_op": o["liq"].mean(), "liq_r_op": o["liq_r"].mean(),
                       "p": p, "p_vs_aleatorio": p_alea, **_metricas(o["liq"].to_numpy()),
                       "total_reais": real * WIN.valor_ponto,
                       "anos_positivos": int((por_ano > 0).sum()), "n_anos": int(por_ano.size),
                       **{f"liq_{a}": v for a, v in por_ano.items()},
                       "dsr": metricas.dsr(por_dia, N_TESTES_DSR, 1.0 / (len(idx) - 1))})
        ops_todas[rg.nome] = o
    res = pd.DataFrame(linhas)
    res["p_holm"] = res["regra"].map(holm(dict(zip(res["regra"], res["p"]))))
    res["passa"] = ((res["liquido_op"] > 0) & (res["p_holm"] < 0.05) & (res["p_vs_aleatorio"] < 0.05)
                    & (res["anos_positivos"] >= 4))
    return res, ops_todas
