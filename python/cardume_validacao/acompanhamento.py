"""Acompanhamento a frente de ROD_F e NAV (docs/pesquisa/2026-12-preregistro-acompanhamento.md).

Reconta tudo desde o inicio do acompanhamento a cada execucao: as regras sao as dos
estudos (momentum.py e noise.py), sem nenhum ajuste.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import momentum, noise

INICIO = pd.Timestamp("2026-12-11")
CUSTO = 12.5
ESCORREGAMENTO_EMBUTIDO = 10.0          # pontos por ida e volta dentro dos 12,5
VALOR_PONTO = 0.20
COLUNAS = ["dia", "dir", "h_ent", "h_sai", "ent", "sai", "saida_leilao"]
# percentil 5 da media diaria liquida nas janelas moveis do backtest (pre-registro)
LIMIARES = {
    "ROD_F": {60: -62.9, 120: -43.8, 250: -15.5},
    "NAV": {60: -105.6, 120: -43.2, 250: -2.1},
}


def baixar_barras(simbolo: str, de: pd.Timestamp, terminal: str | None = None) -> pd.DataFrame:
    """Barras de 1 min pela API Python do MetaTrader 5 (terminal aberto e conectado)."""
    from datetime import datetime, timedelta

    import MetaTrader5 as mt5
    ok = mt5.initialize(path=terminal, portable=True) if terminal else mt5.initialize()
    if not ok:
        raise RuntimeError(f"MetaTrader5.initialize falhou: {mt5.last_error()}")
    try:
        mt5.symbol_select(simbolo, True)
        r = mt5.copy_rates_range(simbolo, mt5.TIMEFRAME_M1, de.to_pydatetime(), datetime.now() + timedelta(days=1))
    finally:
        mt5.shutdown()
    if r is None or len(r) == 0:
        raise RuntimeError(f"sem barras de {simbolo}")
    df = pd.DataFrame(r)
    df["t"] = pd.to_datetime(df["time"], unit="s")
    return df[["t", "open", "high", "low", "close", "tick_volume", "real_volume"]]


def operacoes_rod(barras: pd.DataFrame, inicio: pd.Timestamp = INICIO) -> tuple[pd.DataFrame, list]:
    tab, _ = momentum.tabela_diaria(barras)
    ops = momentum.operacoes(tab)
    sel = (tab["dia"] >= inicio).to_numpy()
    tab, ops = tab[sel].reset_index(drop=True), ops[sel].reset_index(drop=True)
    linhas = []
    for i in range(len(tab)):
        d = ops.loc[i, "dir_ROD_F"]
        if d != 0:
            t_fim = tab.loc[i, "t_fim"]
            linhas.append({"dia": tab.loc[i, "dia"], "dir": int(d),
                           "h_ent": t_fim - pd.Timedelta(minutes=30), "h_sai": t_fim,
                           "ent": tab.loc[i, "p_ini_F"], "sai": tab.loc[i, "p_fim_F"], "saida_leilao": True})
    return pd.DataFrame(linhas, columns=COLUNAS), list(tab["dia"])


def operacoes_nav(barras: pd.DataFrame, inicio: pd.Timestamp = INICIO) -> tuple[pd.DataFrame, list]:
    dias, _ = noise.preparar(barras)
    dias = [d for d in dias if d["dia"] >= inicio]
    linhas = []
    for d in dias:
        for direcao, ent, sai, k_ent, k_sai in noise.simular(d, "NAV", com_indices=True):
            linhas.append({"dia": d["dia"], "dir": direcao, "h_ent": d["horas"][k_ent],
                           "h_sai": d["t_fim"] if k_sai is None else d["horas"][k_sai], "ent": ent, "sai": sai,
                           "saida_leilao": k_sai is None})
    return pd.DataFrame(linhas, columns=COLUNAS), [d["dia"] for d in dias]


class Cotacoes:
    """Bid/ask gravados pelo coletor (<pasta>/<contrato>/ticks_AAAAMMDD.csv)."""

    def __init__(self, pasta: str | Path | None):
        self.pasta = Path(pasta) if pasta else None
        self._cache: dict[str, pd.DataFrame | None] = {}

    def _dia(self, dia: pd.Timestamp) -> pd.DataFrame | None:
        chave = f"{dia:%Y%m%d}"
        if chave not in self._cache:
            arqs = sorted(self.pasta.glob(f"*/ticks_{chave}.csv"), key=lambda a: a.stat().st_size) if self.pasta else []
            df = None
            for arq in reversed(arqs):            # o maior arquivo com bid/ask validos
                x = pd.read_csv(arq, sep=";", usecols=["time_msc", "bid", "ask"])
                x = x[(x["bid"] > 0) & (x["ask"] >= x["bid"])].sort_values("time_msc")
                if len(x):
                    df = x
                    break
            self._cache[chave] = df
        return self._cache[chave]

    def em(self, h: pd.Timestamp) -> tuple[float, float]:
        """Ultimo bid/ask antes de h (ate 1 min antes), ou (nan, nan)."""
        df = self._dia(h.normalize())
        if df is None or df.empty:
            return np.nan, np.nan
        ms = (h - pd.Timestamp("1970-01-01")) // pd.Timedelta(milliseconds=1)
        i = np.searchsorted(df["time_msc"].to_numpy(), ms, side="left") - 1
        if i < 0 or df["time_msc"].iloc[i] < ms - 60_000:
            return np.nan, np.nan
        return float(df["bid"].iloc[i]), float(df["ask"].iloc[i])


def custo_execucao(ops: pd.DataFrame, cot: Cotacoes) -> pd.Series:
    """Pontos a mais que uma ordem a mercado pagaria na ida e volta, contra o preco da barra.

    A saida no fim do dia e no leilao de fechamento (adendo 1 do pre-registro): a ultima
    barra da serie ja traz o preco do leilao, e quem participa do leilao recebe esse
    preco, entao essa perna conta 0."""
    extra = []
    for o in ops.itertuples():
        b1, a1 = cot.em(o.h_ent)
        ida = (a1 - o.ent) if o.dir > 0 else (o.ent - b1)
        if o.saida_leilao:
            volta = 0.0
        else:
            b2, a2 = cot.em(o.h_sai)
            volta = (o.sai - b2) if o.dir > 0 else (a2 - o.sai)
        extra.append(ida + volta)
    return pd.Series(extra, index=ops.index, dtype=float)


def resumo(nome: str, ops: pd.DataFrame, dias: list, custo: float = CUSTO) -> dict:
    """Metricas por operacao e situacao de cada marco das regras de parada."""
    liq = (ops["dir"] * (ops["sai"] - ops["ent"]) - custo).to_numpy(float)
    n = len(dias)
    m = noise._metricas_operacoes(liq) if len(liq) else {}
    marcos = {}
    for marco, lim in LIMIARES[nome].items():
        if n >= marco:
            dentro = (ops["dia"] <= dias[marco - 1]).to_numpy()
            md = float(liq[dentro].sum() / marco)
            marcos[marco] = ("DESCARTAR" if md < lim else "segue", md, lim)
        else:
            marcos[marco] = ("pendente", np.nan, lim)
    return {"estrategia": nome, "pregoes": n, "operacoes": len(liq),
            "liquido_por_pregao": float(liq.sum() / n) if n else np.nan, **m, "marcos": marcos}
