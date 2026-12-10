"""Momentum de fim de dia no WIN (Fase 1), conforme docs/pesquisa/2026-12-preregistro-momentum.md.

Entrada: barras de 1 minuto de uma serie continua sem ajuste (WIN@N), com colunas
time (epoch em segundos, horario do servidor), open, high, low, close.

Referencias:
- Baltussen, Da, Lammers & Martens (2021). "Hedging demand and market intraday
  momentum". Journal of Financial Economics 142(1).
- Gao, Han, Li & Zhou (2018). "Market intraday momentum". Journal of Financial
  Economics 129(2).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from . import benchmark, metricas, pbo
from .fluxo import holm, vencimentos_win

CUSTO_PONTOS = 12.5
TOLERANCIA = pd.Timedelta(minutes=10)
INICIO_MAX = pd.Timedelta(hours=9, minutes=10)
JANELAS = {  # nome: (inicio, fim) em minutos antes de T_fim
    "F": (30, 0),
    "V": (55, 25),
}
SINAIS = ("ROD", "PMH", "CONC")
VARIANTES = [f"{s}_{j}" for j in JANELAS for s in SINAIS]


def ler_barras(arquivo: str | Path) -> pd.DataFrame:
    df = pd.read_csv(arquivo)
    df["t"] = pd.to_datetime(df["time"], unit="s")
    cols = ["t", "open", "close"] + [c for c in ("high", "low", "tick_volume", "real_volume") if c in df]
    return df[cols].sort_values("t").reset_index(drop=True)


def _preco_antes(t: np.ndarray, close: np.ndarray, h: np.datetime64) -> float:
    """Fechamento da ultima barra que comeca antes de h, se ela comecar ate 10 min antes."""
    i = np.searchsorted(t, h, side="left") - 1
    if i < 0 or t[i] < h - TOLERANCIA.to_timedelta64():
        return np.nan
    return float(close[i])


def _dias_de_rolagem(dias: list[pd.Timestamp]) -> set:
    """Primeiro pregao no ou apos cada vencimento nominal (feriado empurra) e o seguinte."""
    fora = set()
    idx = pd.DatetimeIndex(dias)
    for ano in range(idx.min().year, idx.max().year + 1):
        for v in vencimentos_win(ano):
            k = idx.searchsorted(v)
            for j in (k, k + 1):
                if j < len(idx):
                    fora.add(idx[j])
    return fora


def fim_sessao(dia: pd.Timestamp, tempos: pd.Series) -> pd.Timestamp:
    """T_fim do pre-registro: 18:25 se ha barra entre 18:00 e 18:24, senao 17:55 se ha
    barra entre 17:30 e 17:54, senao NaT. Barras a partir de 18:25 sao ignoradas."""
    hm = tempos[tempos < dia + pd.Timedelta(hours=18, minutes=25)] - dia
    if ((hm >= pd.Timedelta(hours=18)) & (hm < pd.Timedelta(hours=18, minutes=25))).any():
        return dia + pd.Timedelta(hours=18, minutes=25)
    if ((hm >= pd.Timedelta(hours=17, minutes=30)) & (hm < pd.Timedelta(hours=17, minutes=55))).any():
        return dia + pd.Timedelta(hours=17, minutes=55)
    return pd.NaT


def tabela_diaria(barras: pd.DataFrame, excluir_rolagem: bool = True, fim_f=None, rolagem_f=None) -> tuple[pd.DataFrame, list[str]]:
    """Uma linha por pregao com os precos do pre-registro e o motivo de exclusao."""
    linhas = []
    for dia, g in barras.groupby(barras["t"].dt.normalize()):
        t = g["t"].to_numpy()
        c = g["close"].to_numpy()
        t_fim = (fim_f or fim_sessao)(dia, g["t"])
        lin = {"dia": dia, "t_fim": t_fim, "inicio_ok": (t[0] - dia.to_datetime64()) <= INICIO_MAX.to_timedelta64()}
        if pd.notna(t_fim):
            lin["p_fim"] = _preco_antes(t, c, t_fim.to_datetime64())
            lin["p_0930"] = _preco_antes(t, c, (dia + pd.Timedelta(hours=9, minutes=30)).to_datetime64())
            for nome, (ini, fim) in JANELAS.items():
                lin[f"p_ini_{nome}"] = _preco_antes(t, c, (t_fim - pd.Timedelta(minutes=ini)).to_datetime64())
                lin[f"p_fim_{nome}"] = _preco_antes(t, c, (t_fim - pd.Timedelta(minutes=fim)).to_datetime64())
        linhas.append(lin)
    tab = pd.DataFrame(linhas).sort_values("dia").reset_index(drop=True)
    tab["p_fim_ant"] = tab["p_fim"].shift(1)

    rolagem = (rolagem_f or _dias_de_rolagem)(list(tab["dia"])) if excluir_rolagem else set()
    precos = ["p_fim", "p_fim_ant", "p_0930"] + [f"p_{a}_{j}" for j in JANELAS for a in ("ini", "fim")]
    motivo = []
    for _, r in tab.iterrows():
        if r["dia"] in rolagem:
            motivo.append("vencimento ou rolagem")
        elif pd.isna(r["t_fim"]):
            motivo.append("sem fim de sessao reconhecivel")
        elif not r["inicio_ok"]:
            motivo.append("pregao comeca depois das 09:10")
        elif r[precos].isna().any():
            motivo.append("falta barra perto de um horario usado")
        else:
            motivo.append("")
    tab["excluido"] = motivo
    excluidos = [f"{r.dia:%Y%m%d}: {r.excluido}" for r in tab.itertuples() if r.excluido]
    return tab[tab["excluido"] == ""].reset_index(drop=True), excluidos


def operacoes(tab: pd.DataFrame) -> pd.DataFrame:
    """Sinais, retornos das janelas e resultado bruto em pontos de cada variante, por dia."""
    out = pd.DataFrame({"dia": tab["dia"]})
    pmh = np.log(tab["p_0930"] / tab["p_fim_ant"])
    for j in JANELAS:
        ini, fim = tab[f"p_ini_{j}"], tab[f"p_fim_{j}"]
        rod = np.log(ini / tab["p_fim_ant"])
        out[f"r_{j}"] = np.log(fim / ini)
        out[f"var_{j}"] = fim - ini
        out[f"sinal_ROD_{j}"] = rod
        out[f"sinal_PMH_{j}"] = pmh
        d_rod, d_pmh = np.sign(rod), np.sign(pmh)
        dirs = {"ROD": d_rod, "PMH": d_pmh, "CONC": np.where(d_rod == d_pmh, d_rod, 0.0)}
        for s, d in dirs.items():
            out[f"dir_{s}_{j}"] = d
            out[f"{s}_{j}"] = d * (fim - ini)
    out["ano"] = np.where(out["dia"].dt.year < 2022, 2022, out["dia"].dt.year)
    return out


def _regressao_hc1(y, x) -> tuple[float, float]:
    """b e p-valor (bilateral) de y = a + b x com erro padrao robusto HC1."""
    y, x = np.asarray(y, float), np.asarray(x, float)
    X = np.column_stack([np.ones_like(x), x])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    n, k = X.shape
    xtx = np.linalg.inv(X.T @ X)
    cov = xtx @ (X.T * e**2) @ X @ xtx * n / (n - k)
    t = beta[1] / np.sqrt(cov[1, 1])
    return float(beta[1]), float(2 * stats.t.sf(abs(t), n - k))


def estudo(ops: pd.DataFrame, custo: float = CUSTO_PONTOS) -> dict:
    """Testes 1 a 5 do pre-registro. Devolve tabelas e o veredito."""
    regs = []
    for j in JANELAS:
        for s in ("ROD", "PMH"):
            b, p = _regressao_hc1(ops[f"r_{j}"], ops[f"sinal_{s}_{j}"])
            regs.append({"sinal": s, "janela": j, "b": b, "p": p})

    linhas, diario = [], {}
    for v in VARIANTES:
        s, j = v.split("_")
        opera = ops[f"dir_{s}_{j}"] != 0
        bruto = ops.loc[opera, v]
        liq = bruto - custo
        diario[v] = np.where(opera, ops[v] - custo, 0.0)
        t, p = stats.ttest_1samp(liq, 0.0, alternative="greater")
        por_ano = (ops.loc[opera].assign(liq=liq).groupby("ano")["liq"].mean())
        linhas.append({
            "variante": v, "n_ops": int(opera.sum()),
            "bruto": float(bruto.mean()), "liquido": float(liq.mean()), "t": float(t), "p": float(p),
            "sempre_comprado": float(ops.loc[opera, f"var_{j}"].mean()),
            "liq_5": float((bruto - 5).mean()), "liq_20": float((bruto - 20).mean()),
            "anos_positivos": int((por_ano > 0).sum()), "n_anos": int(por_ano.size),
            **{f"liq_{a}": float(x) for a, x in por_ano.items()},
            "sharpe_anual": metricas.sharpe_anualizado(diario[v]),
            "acerto": float((liq > 0).mean()),
            "payoff": float(liq[liq > 0].mean() / -liq[liq < 0].mean()),
            "fator_lucro": float(liq[liq > 0].sum() / -liq[liq < 0].sum()),
            "max_rebaixamento": float((np.cumsum(liq.to_numpy()) - np.maximum.accumulate(np.cumsum(liq.to_numpy()))).min()),
            "p_vs_aleatorio": benchmark.benchmark_direcao_aleatoria(
                ops.loc[opera, f"dir_{s}_{j}"], ops.loc[opera, f"var_{j}"], valor_ponto=1.0).p_valor,
        })
    res = pd.DataFrame(linhas)
    ajust = holm(dict(zip(res["variante"], res["p"])))
    res["p_holm"] = res["variante"].map(ajust)

    matriz = np.column_stack([diario[v] for v in VARIANTES])
    d = metricas.dsr_de_matriz(matriz)
    # DSR (adendo 1 do pre-registro): variancia dos Sharpe SOB A HIPOTESE NULA, 1/(T-1),
    # e nao a dispersao observada entre as 6, que aqui mede diferencas reais (janela,
    # custo), nao sorte de selecao. A versao com a dispersao observada fica como informacao.
    var_nula = 1.0 / (len(ops) - 1)
    res["dsr"] = [metricas.dsr(diario[v], len(VARIANTES), var_nula) for v in VARIANTES]
    res["dsr_var_observada"] = [metricas.dsr(diario[v], len(VARIANTES), d["variancia_sharpes"]) for v in VARIANTES]
    p_bo = pbo.pbo_cscv(matriz, n_blocos=16)
    res["passa"] = ((res["p_holm"] < 0.05) & (res["dsr"] >= 0.95)
                    & (res["anos_positivos"] >= 4) & (res["bruto"] > res["sempre_comprado"]))
    return {"regressoes": pd.DataFrame(regs), "resultado": res, "dsr": d, "pbo": p_bo,
            "matriz": pd.DataFrame(matriz, columns=VARIANTES, index=ops["dia"])}
