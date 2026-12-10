"""Limiares de parada do acompanhamento: uso: python limiares_acompanhamento.py <barras M1 WIN@N>"""
import numpy as np, pandas as pd, sys
sys.path.insert(0, ".")
from cardume_validacao import momentum, noise
b = momentum.ler_barras(sys.argv[1])
tab, _ = momentum.tabela_diaria(b)
ops = momentum.operacoes(tab)
rod_liq = np.where(ops["dir_ROD_F"] != 0, ops["ROD_F"] - 12.5, 0.0)
rod_ntr = (ops["dir_ROD_F"] != 0).astype(float).to_numpy()
dias, _ = noise.preparar(b)
r = noise.estudo(dias)
nav_liq = r["diario"]["NAV"].to_numpy()
o = r["operacoes"]["NAV"]
nav_ntr = o.groupby("dia").size().reindex(r["diario"].index, fill_value=0).to_numpy(float)
for N in (60, 120, 250):
  for nome, liq, ntr in (("ROD_F", rod_liq, rod_ntr), ("NAV", nav_liq, nav_ntr)):
    bruto = liq + 12.5 * ntr
    mg = bruto.sum() / ntr.sum()
    nulo = (bruto - mg * ntr) - 12.5 * ntr
    jan = pd.Series(liq).rolling(N).mean().dropna()
    jan0 = pd.Series(nulo).rolling(N).mean().dropna()
    p5 = jan.quantile(0.05)
    print(f"N={N} {nome}: p5 {p5:.2f} pts/dia | sistema sem vantagem fica abaixo do p5 em {(jan0 < p5).mean():.1%}")
