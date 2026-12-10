"""Noise area + VWAP no WIN (Fase 1), conforme docs/pesquisa/2026-12-preregistro-noise-area.md.

Referencia: Zarattini, Aziz & Barbon (2025). "Beat the Market: An Effective Intraday
Momentum Strategy for S&P500 ETF (SPY)". Swiss Finance Institute RP 24-97.
"""

from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from scipy import stats

from . import benchmark, metricas
from .fluxo import holm
from .momentum import INICIO_MAX, _dias_de_rolagem, _preco_antes, fim_sessao

CUSTO_PONTOS = 12.5
LOOKBACK = 14
N_TESTES_DSR = 8          # 6 variantes de momentum + 2 daqui, nos mesmos dados
VARIANTES = ("NA", "NAV")
VALOR_PONTO = 0.20


def _grade(dia: pd.Timestamp, t_fim: pd.Timestamp) -> list[pd.Timestamp]:
    h, out = dia + pd.Timedelta(hours=9, minutes=30), []
    while h <= t_fim - pd.Timedelta(minutes=30):
        out.append(h)
        h += pd.Timedelta(minutes=30)
    return out


def preparar(barras: pd.DataFrame, excluir_rolagem: bool = True, fim_f=None, rolagem_f=None) -> tuple[list[dict], list[str]]:
    """Um dicionario por pregao valido com precos, VWAP, faixas e horarios de decisao."""
    vol_col = "real_volume" if "real_volume" in barras else None
    brutos = []
    for dia, g in barras.groupby(barras["t"].dt.normalize()):
        t = g["t"].to_numpy()
        c = g["close"].to_numpy()
        t_fim = (fim_f or fim_sessao)(dia, g["t"])
        reg = {"dia": dia, "t_fim": t_fim, "inicio_ok": (t[0] - dia.to_datetime64()) <= INICIO_MAX.to_timedelta64(),
               "abertura": float(g["open"].iloc[0])}
        if pd.notna(t_fim):
            reg["p_fim"] = _preco_antes(t, c, t_fim.to_datetime64())
            # razoes |P(h)/A - 1| em toda a grade possivel (ate 18:00), para a faixa dos dias seguintes
            grade_max = _grade(dia, dia + pd.Timedelta(hours=18, minutes=30))
            reg["razao"] = {h - dia: abs(_preco_antes(t, c, h.to_datetime64()) / reg["abertura"] - 1) for h in grade_max}
            grade = _grade(dia, t_fim)
            reg["horas"] = grade
            reg["precos"] = np.array([_preco_antes(t, c, h.to_datetime64()) for h in grade])
            hi = g["high"].to_numpy() if "high" in g else c
            lo = g["low"].to_numpy() if "low" in g else c
            v = g[vol_col].to_numpy(float) if vol_col else np.ones(len(g))
            if vol_col and "tick_volume" in g:
                v = np.where(v > 0, v, g["tick_volume"].to_numpy(float))
            tipico = (hi + lo + c) / 3.0
            cum_pv, cum_v = np.cumsum(tipico * v), np.cumsum(v)
            vw = []
            for h in grade:
                i = np.searchsorted(t, h.to_datetime64(), side="left") - 1
                vw.append(cum_pv[i] / cum_v[i] if i >= 0 and cum_v[i] > 0 else np.nan)
            reg["vwap"] = np.array(vw)
        brutos.append(reg)

    rolagem = (rolagem_f or _dias_de_rolagem)([r["dia"] for r in brutos]) if excluir_rolagem else set()
    dias, excluidos, historico, f_ant = [], [], [], np.nan
    for r in brutos:
        motivo = ""
        if r["dia"] in rolagem:
            motivo = "vencimento ou rolagem"
        elif pd.isna(r["t_fim"]):
            motivo = "sem fim de sessao reconhecivel"
        elif not r["inicio_ok"]:
            motivo = "pregao comeca depois das 09:10"
        elif (np.isnan(r["precos"]).any() or np.isnan(r["vwap"]).any() or np.isnan(r["p_fim"])
              or np.isnan(f_ant)):
            motivo = "falta barra perto de um horario usado"
        f_ant_dia = f_ant
        if pd.notna(r["t_fim"]) and not np.isnan(r.get("p_fim", np.nan)):
            f_ant = r["p_fim"]
        if motivo:
            excluidos.append(f"{r['dia']:%Y%m%d}: {motivo}")
            continue
        if len(historico) < LOOKBACK:
            excluidos.append(f"{r['dia']:%Y%m%d}: menos de {LOOKBACK} pregoes anteriores para a faixa")
            historico.append(r["razao"])
            continue
        sig = []
        for h in r["horas"]:
            vals = [x[h - r["dia"]] for x in historico[-3 * LOOKBACK:] if not np.isnan(x.get(h - r["dia"], np.nan))]
            sig.append(np.mean(vals[-LOOKBACK:]) if len(vals) >= LOOKBACK else np.nan)
        sig = np.array(sig)
        historico.append(r["razao"])
        if np.isnan(sig).any():
            excluidos.append(f"{r['dia']:%Y%m%d}: faixa incompleta")
            continue
        a = r["abertura"]
        dias.append({"dia": r["dia"], "horas": r["horas"], "t_fim": r["t_fim"],
                     "precos": r["precos"], "vwap": r["vwap"], "p_fim": r["p_fim"],
                     "teto": max(a, f_ant_dia) * (1 + sig), "piso": min(a, f_ant_dia) * (1 - sig)})
    return dias, excluidos


def simular(dia: dict, variante: str, com_indices: bool = False) -> list[tuple]:
    """Operacoes do dia: (direcao, entrada, saida). Com com_indices, acrescenta o indice
    do horario de entrada e o de saida na grade (None = saida no fim do dia)."""
    ops, pos, entrada, k_ent, saiu_agora = [], 0, 0.0, 0, False
    for k, p in enumerate(dia["precos"]):
        saiu_agora = False
        if variante == "NAV" and pos != 0:
            if pos > 0 and p < max(dia["teto"][k], dia["vwap"][k]):
                ops.append((1, entrada, p, k_ent, k)); pos, saiu_agora = 0, True
            elif pos < 0 and p > min(dia["piso"][k], dia["vwap"][k]):
                ops.append((-1, entrada, p, k_ent, k)); pos, saiu_agora = 0, True
        if pos == 0 and not saiu_agora and not (variante == "NA" and ops):
            if p > dia["teto"][k]:
                pos, entrada, k_ent = 1, p, k
            elif p < dia["piso"][k]:
                pos, entrada, k_ent = -1, p, k
    if pos != 0:
        ops.append((pos, entrada, dia["p_fim"], k_ent, None))
    return ops if com_indices else [o[:3] for o in ops]


def _metricas_operacoes(liq: np.ndarray) -> dict:
    g, p = liq[liq > 0], liq[liq < 0]
    curva = np.cumsum(liq)
    seq = max((sum(1 for _ in grp) for perde, grp in itertools.groupby(liq < 0) if perde), default=0)
    return {
        "acerto": float(g.size / liq.size) if liq.size else np.nan,
        "ganho_medio": float(g.mean()) if g.size else np.nan,
        "perda_media": float(p.mean()) if p.size else np.nan,
        "payoff": float(g.mean() / -p.mean()) if g.size and p.size else np.nan,
        "fator_lucro": float(g.sum() / -p.sum()) if p.size else np.nan,
        "total_pts": float(liq.sum()),
        "total_reais": float(liq.sum() * VALOR_PONTO),
        "max_rebaixamento": float((curva - np.maximum.accumulate(np.maximum(curva, 0))).min()) if liq.size else 0.0,
        "maior_seq_perdas": int(seq),
    }


def estudo(dias: list[dict], custo: float = CUSTO_PONTOS) -> dict:
    datas = pd.DatetimeIndex([d["dia"] for d in dias])
    anos = np.where(datas.year < 2022, 2022, datas.year)
    linhas, diario, todas = [], {}, {}
    for v in VARIANTES:
        por_dia, ops = np.zeros(len(dias)), []
        for i, d in enumerate(dias):
            for direcao, ent, sai in simular(d, v):
                pnl = direcao * (sai - ent)
                ops.append((datas[i], anos[i], direcao, sai - ent, pnl))
                por_dia[i] += pnl - custo
        o = pd.DataFrame(ops, columns=["dia", "ano", "dir", "var", "bruto"])
        o["liq"] = o["bruto"] - custo
        todas[v], diario[v] = o, por_dia
        t, p = stats.ttest_1samp(por_dia, 0.0, alternative="greater")
        por_ano = pd.Series(por_dia).groupby(anos).sum()
        b = benchmark.benchmark_direcao_aleatoria(o["dir"], o["var"], valor_ponto=1.0)
        linhas.append({
            "variante": v, "pregoes": len(dias), "dias_com_op": int((o.groupby("dia").size() > 0).sum()),
            "n_ops": len(o), "bruto_op": float(o["bruto"].mean()), "liquido_op": float(o["liq"].mean()),
            "liquido_dia": float(por_dia.mean()), "t": float(t), "p": float(p),
            "p_vs_aleatorio": b.p_valor,
            "liq_op_custo5": float((o["bruto"] - 5).mean()), "liq_op_custo20": float((o["bruto"] - 20).mean()),
            **_metricas_operacoes(o["liq"].to_numpy()),
            "anos_positivos": int((por_ano > 0).sum()), "n_anos": int(por_ano.size),
            **{f"liq_{a}": float(x) for a, x in por_ano.items()},
            "sharpe_anual": metricas.sharpe_anualizado(por_dia),
            "dsr": metricas.dsr(por_dia, N_TESTES_DSR, 1.0 / (len(dias) - 1)),
        })
    res = pd.DataFrame(linhas)
    ajust = holm(dict(zip(res["variante"], res["p"])))
    res["p_holm"] = res["variante"].map(ajust)
    res["passa"] = ((res["p_holm"] < 0.05) & (res["p_vs_aleatorio"] < 0.05)
                    & (res["dsr"] >= 0.95) & (res["anos_positivos"] >= 4))
    return {"resultado": res, "operacoes": todas,
            "diario": pd.DataFrame(diario, index=datas)}
