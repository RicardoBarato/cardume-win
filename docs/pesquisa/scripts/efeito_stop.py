"""Efeito do stop de catastrofe no backtest e limites de parada: python efeito_stop.py <barras M1 WIN@N>"""
import sys; sys.path.insert(0, ".")
import numpy as np, pandas as pd
from cardume_validacao import momentum, noise, acompanhamento as ac
b = momentum.ler_barras(sys.argv[1])
ini = pd.Timestamp("2021-01-01")
for nome, pura_f, stop_f in (("ROD_F", ac.operacoes_rod, ac.rod_com_stop), ("NAV", ac.operacoes_nav, ac.nav_com_stop)):
    for versao, f in (("pura", pura_f), ("com stop", stop_f)):
        ops, dias = f(b, ini)
        liq = (ops.dir * (ops.sai - ops.ent) - 12.5).to_numpy()
        m = noise._metricas_operacoes(liq)
        dia_liq = pd.Series(liq, index=ops.dia.values).groupby(level=0).sum().reindex(pd.DatetimeIndex(dias), fill_value=0).to_numpy()
        anos = pd.Series(dia_liq, index=pd.DatetimeIndex(dias)).groupby(lambda x: max(x.year, 2022)).sum()
        rng = np.random.default_rng(0); dds = []
        for _ in range(5000):
            cur = np.cumsum(rng.choice(dia_liq, 250)); dds.append((cur - np.maximum.accumulate(np.maximum(cur, 0))).min())
        txt = (f"{nome:5s} {versao:8s}: ops {len(liq)} | acerto {m['acerto']:.1%} | payoff {m['payoff']:.2f} | FL {m['fator_lucro']:.2f} | "
               f"liq/op {liq.mean():+.1f} | liq/pregao {dia_liq.mean():+.1f} | pior op {liq.min():.0f} | perda p99 {np.percentile(liq,1):.0f} | "
               f"DD 1 ano p95 R$ {np.percentile(dds,5)*0.2:.0f} | anos {anos.round(0).astype(int).tolist()}")
        if versao == "com stop":
            txt += f" | stopadas {ops.stopado.mean():.1%} | stop medio {ops.stop.mean():.0f} pts"
            lim = {}
            for N in (60, 120, 250):
                lim[N] = round(float(pd.Series(dia_liq).rolling(N).mean().dropna().quantile(0.05)), 1)
            txt += f"\n      limites de parada (p5 das janelas): {lim}"
        print(txt)
