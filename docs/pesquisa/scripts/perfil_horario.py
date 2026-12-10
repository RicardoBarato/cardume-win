"""Perfil intradiario do WIN por meia hora (exploratorio): python perfil_horario.py <barras M1 WIN@N>"""
import sys; sys.path.insert(0, ".")
import numpy as np, pandas as pd
from cardume_validacao.momentum import _dias_de_rolagem, fim_sessao
b = pd.read_csv(sys.argv[1]); b["t"] = pd.to_datetime(b.time, unit="s"); b["dia"] = b.t.dt.normalize()
rol = _dias_de_rolagem(sorted(b.dia.unique()))
b = b[~b.dia.isin(rol)]
fins = b.groupby("dia")["t"].apply(lambda s: fim_sessao(s.iloc[0].normalize(), s))
b["regime"] = b.dia.map(fins).dt.strftime("%H:%M")   # 18:25 = NY abre 11:30; 17:55 = NY abre 10:30
b = b[b.t.dt.time < pd.Timestamp("18:24").time()]
b["d"] = b.groupby("dia").close.diff()
b["slot"] = b.t.dt.floor("30min").dt.strftime("%H:%M")
g = b.groupby(["regime", "dia", "slot"]).agg(ini=("open", "first"), fim=("close", "last"), cam=("d", lambda s: s.abs().sum()), vol=("real_volume", "sum"))
g["liq"] = (g.fim - g.ini).abs()
g["efic"] = g.liq / g.cam
g = g.reset_index()
# persistencia: retorno do slot x retorno da hora seguinte (2 slots), correlacao por slot
g = g.sort_values(["dia", "slot"])
g["r"] = g.fim - g.ini
g["r_prox"] = g.groupby("dia")["r"].shift(-1) + g.groupby("dia")["r"].shift(-2)
out = g.groupby(["regime", "slot"]).apply(lambda x: pd.Series({
    "dias": len(x), "anda_pts": x.liq.median(), "caminho_pts": x.cam.median(),
    "eficiencia": x.efic.mean(), "volume_mil": x.vol.median() / 1000,
    "corr_c_hora_seguinte": x[["r", "r_prox"]].dropna().corr().iloc[0, 1]}), include_groups=False)
pd.set_option("display.width", 200)
for reg, nome in (("18:25", "NY abre 11:30 (EUA no horario padrao)"), ("17:55", "NY abre 10:30 (EUA no horario de verao)")):
    print(f"\n=== {nome} ===")
    print(out.loc[reg].round(3).to_string())
