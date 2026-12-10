"""Varrida de stops no WIN (docs/pesquisa/2026-12-preregistro-varrida.md).

Parte 1: taxa de "rompe e volta" em 3 niveis, contra o placebo embaralhado do estudo de
gestao. Parte 2: entrada a favor da volta, uma regra por nivel.

Fundos sao tratados como topos no preco espelhado (-preco), como em gestao.simular.
Detalhe de implementacao: enquanto uma varrida esta em observacao (ate a volta ou 10
barras), o mesmo lado do mesmo nivel nao abre outro rompimento.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from . import metricas
from .fluxo import holm
from .gestao import _continuo, embaralhar, simular
from .lote import WIN, Dia, _metricas

SEMENTE_PLACEBO = 20261212
N_PLACEBO = 20
N_TESTES_DSR = 37
PENETRA = 0.03          # em A
JANELA = 10             # barras, contando a do rompimento
STOP_MIN = 0.25         # em A
ALVO_X = 2.0
MAX_OPS_DIA = 3
NIVEIS = ("N1_30MIN", "N2_DIA", "N3_ONTEM")
REGRAS = {"V1_30MIN": "N1_30MIN", "V2_DIA": "N2_DIA", "V3_ONTEM": "N3_ONTEM"}


def _minuto(t, dia):
    return ((t - np.datetime64(dia.to_datetime64())) // np.timedelta64(1, "m")).astype(int)


def detectar(h, c, mins, nivel, amp, nivel_ontem=None):
    """Rompimentos de TOPO e varridas num pregao.

    h, c: maximas e fechamentos (1-D). mins: minuto do dia de cada barra. nivel: tipo.
    Devolve lista de (i rompimento, k volta ou -1, nivel, extremo)."""
    n = h.size
    ini = 9 * 60 + 30 if nivel == "N3_ONTEM" else 10 * 60
    fim = 17 * 60
    pen = PENETRA * amp
    out, ultimo, i = [], None, 0
    maxacc = np.maximum.accumulate(h)
    while i < n:
        m = mins[i]
        if m < ini or m >= fim:
            i += 1
            continue
        if nivel == "N1_30MIN":
            if i < 30:
                i += 1
                continue
            L = h[i - 30:i].max()
        elif nivel == "N2_DIA":
            if i == 0:
                i += 1
                continue
            L = maxacc[i - 1]
        else:
            L = nivel_ontem
        if h[i] >= L + pen and (ultimo is None or L != ultimo):
            fim_obs = min(i + JANELA, n)
            volta = np.nonzero(c[i:fim_obs] < L)[0]
            k = i + int(volta[0]) if volta.size else -1
            ate = k if k >= 0 else fim_obs - 1
            out.append((i, k, float(L), float(h[i:ate + 1].max())))
            ultimo = L
            if nivel == "N3_ONTEM":
                break
            i = ate + 1
            continue
        i += 1
    return out


def eventos_dia(o, h, l, c, mins, amp, max_ant, min_ant):
    """{nivel: [(lado, i, k, nivel, extremo)]}, lado +1 = topo, -1 = fundo (precos reais)."""
    res = {}
    for nv in NIVEIS:
        ev = []
        for lado, hh, cc, ont in ((1, h, c, max_ant), (-1, -l, -c, -min_ant)):
            for i, k, L, ext in detectar(hh, cc, mins, nv, amp, ont):
                ev.append((lado, i, k, lado * L, lado * ext))
        res[nv] = ev
    return res


# --- Parte 1 ------------------------------------------------------------------------------

def parte_1(dias: list[Dia], n_placebo=N_PLACEBO):
    rng = np.random.default_rng(SEMENTE_PLACEBO)
    linhas, eventos = [], {}
    for d in dias:
        t, o, h, l, c = _continuo(d)
        mins = _minuto(t, d.dia)
        real = eventos_dia(o, h, l, c, mins, d.amp20, d.max_ant, d.min_ant)
        eventos[d.dia] = (real, t, o, h, l, c)
        plac = {nv: [0, 0] for nv in NIVEIS}
        for _ in range(n_placebo):
            po, ph, pl, pc, _pf = embaralhar(o, h, l, c, d.p_fim, rng)
            for nv, ev in eventos_dia(po, ph, pl, pc, mins, d.amp20, d.max_ant, d.min_ant).items():
                plac[nv][0] += len(ev)
                plac[nv][1] += sum(1 for e in ev if e[2] >= 0)
        for nv in NIVEIS:
            ev = real[nv]
            vs = [e for e in ev if e[2] >= 0]
            linhas.append({"dia": d.dia, "nivel": nv, "rompimentos": len(ev), "varridas": len(vs),
                           "plac_rompimentos": plac[nv][0] / n_placebo, "plac_varridas": plac[nv][1] / n_placebo,
                           "taxa": len(vs) / len(ev) if ev else np.nan,
                           "taxa_placebo": plac[nv][1] / plac[nv][0] if plac[nv][0] else np.nan,
                           "pavio_pts": float(np.mean([e[0] * (e[4] - e[3]) for e in vs])) if vs else np.nan,
                           "amp": d.amp20})
    return pd.DataFrame(linhas), eventos


def avaliar_1(diario: pd.DataFrame) -> pd.DataFrame:
    out = []
    for nv, g in diario.groupby("nivel", sort=False):
        g = g.dropna(subset=["taxa", "taxa_placebo"])
        dif = (g["taxa"] - g["taxa_placebo"]).to_numpy()
        anos = np.where(g["dia"].dt.year < 2022, 2022, g["dia"].dt.year)
        por_ano = pd.Series(dif).groupby(anos).mean()
        t, p = stats.ttest_1samp(dif, 0.0)
        tot = diario[diario["nivel"] == nv]
        out.append({"nivel": nv, "pregoes": len(g), "rompimentos_dia": tot["rompimentos"].mean(),
                    "varridas_dia": tot["varridas"].mean(), "plac_rompimentos_dia": tot["plac_rompimentos"].mean(),
                    "taxa_real": tot["varridas"].sum() / tot["rompimentos"].sum(),
                    "taxa_placebo": tot["plac_varridas"].sum() / tot["plac_rompimentos"].sum(),
                    "dif_media": dif.mean(), "t": t, "p": p, "anos_pos": int((por_ano > 0).sum()),
                    "n_anos": int(por_ano.size), **{f"dif_{a}": v for a, v in por_ano.items()},
                    "pavio_pts": tot["pavio_pts"].mean(), "pavio_A": (tot["pavio_pts"] / tot["amp"]).mean()})
    res = pd.DataFrame(out)
    res["p_holm"] = res["nivel"].map(holm(dict(zip(res["nivel"], res["p"]))))
    res["passa"] = (res["dif_media"] > 0) & (res["p_holm"] < 0.05) & (res["anos_pos"] >= 4)
    return res


# --- Parte 2 ------------------------------------------------------------------------------

def _candidatas(d: Dia, ev, t, o, h, l, c):
    """Para cada varrida: horario de entrada e, para cada direcao, (bruto, fim)."""
    lim = np.datetime64((d.dia + pd.Timedelta(hours=17)).to_datetime64())
    tfim = np.datetime64(d.t_fim.to_datetime64())
    cands = []
    for lado, i, k, L, ext in sorted((e for e in ev if e[2] >= 0), key=lambda e: e[2]):
        h_ent = t[k] + np.timedelta64(1, "m")
        if h_ent > lim or k + 1 >= t.size:
            continue
        ent = float(c[k])
        dist = max(abs(ext - ent) + WIN.tick, STOP_MIN * d.amp20)
        res = {}
        for dr in (1, -1):
            b, ks = simular(o, h, l, d.p_fim, [k + 1], [ent], [dr], dist, ALVO_X * dist)
            fim_t = t[ks[0]] + np.timedelta64(1, "m") if ks[0] < t.size else tfim
            res[dr] = (float(b[0]), fim_t)
        cands.append((h_ent, -lado, res, dist))
    return cands


def _sequencia(cands, dirs):
    livre, ops = None, []
    for (h_ent, _d, res, dist), dr in zip(cands, dirs):
        if len(ops) >= MAX_OPS_DIA:
            break
        if livre is not None and h_ent < livre:
            continue
        b, fim = res[dr]
        ops.append((h_ent, dr, b, dist))
        livre = fim
    return ops


def parte_2(dias: list[Dia], eventos: dict, custo=WIN.custo_pts, n_sim=2000):
    rng = np.random.default_rng(SEMENTE_PLACEBO)
    datas = pd.DatetimeIndex([d.dia for d in dias])
    linhas, todas = [], {}
    for regra, nv in REGRAS.items():
        cache, ops = [], []
        for d in dias:
            real, t, o, h, l, c = eventos[d.dia]
            cands = _candidatas(d, real[nv], t, o, h, l, c)
            if not cands:
                continue
            cache.append(cands)
            for h_ent, dr, b, dist in _sequencia(cands, [x[1] for x in cands]):
                ops.append({"dia": d.dia, "dir": dr, "h_ent": pd.Timestamp(h_ent), "bruto": b, "stop_pts": dist})
        o_ = pd.DataFrame(ops)
        o_["liq"] = o_["bruto"] - custo
        por_dia = o_.groupby("dia")["liq"].sum().reindex(datas, fill_value=0.0).to_numpy()
        t_, p = stats.ttest_1samp(por_dia, 0.0, alternative="greater")
        real_tot = o_["liq"].sum()
        sims = np.zeros(n_sim)
        for cands in cache:
            if len(cands) == 1:
                r = cands[0][2]
                sims += np.where(rng.random(n_sim) < 0.5, r[1][0], r[-1][0]) - custo
                continue
            for s in range(n_sim):
                dirs = rng.choice([-1, 1], len(cands))
                sims[s] += sum(b - custo for _h, _d, b, _x in _sequencia(cands, dirs))
        p_alea = float((np.sum(sims >= real_tot) + 1) / (n_sim + 1))
        anos = np.where(datas.year < 2022, 2022, datas.year)
        por_ano = pd.Series(por_dia).groupby(anos).sum()
        linhas.append({"regra": regra, "pregoes": len(datas), "n_ops": len(o_),
                       "bruto_op": o_["bruto"].mean(), "liquido_op": o_["liq"].mean(),
                       "stop_medio_pts": o_["stop_pts"].mean(), "p": p, "p_vs_aleatorio": p_alea,
                       **_metricas(o_["liq"].to_numpy()), "total_reais": real_tot * WIN.valor_ponto,
                       "anos_positivos": int((por_ano > 0).sum()), "n_anos": int(por_ano.size),
                       **{f"liq_{a}": v for a, v in por_ano.items()},
                       "dsr": metricas.dsr(por_dia, N_TESTES_DSR, 1.0 / (len(datas) - 1))})
        todas[regra] = o_
    res = pd.DataFrame(linhas)
    res["p_holm"] = res["regra"].map(holm(dict(zip(res["regra"], res["p"]))))
    res["passa"] = ((res["liquido_op"] > 0) & (res["p_holm"] < 0.05) & (res["p_vs_aleatorio"] < 0.05)
                    & (res["anos_positivos"] >= 4))
    return res, todas
